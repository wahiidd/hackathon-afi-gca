"""Le chemin « contrôle du plan 2026 » d'Afif (B31) : lecture du plan → procedure_for_amount par ligne → réponse
écrite par le code, sans LLM.

Utilisé par `POST /afif/chat` (« contrôle le plan 2026 ») et par la route typée `GET /afif/plan-2026/controle`.
Les chiffres de la réponse sont des étiquettes {Fn} :
- montant et fourchette d'une ligne : ceux rendus par `procedure_for_amount` (règle 1 de CLAUDE.md) ;
- comptes (lignes conformes…) et année du plan : déclarés sur l'enveloppe « plan_2026 », qui représente la
  lecture SQL du plan (source « annual_plan », avec sa date d'import), et sa note le dit à l'utilisateur.
Le texte est en français pour les trois langues (la réponse trilingue d'Afif arrive en B38, a_faire.md).
"""
from __future__ import annotations

import logging
import re
import uuid
from datetime import date
from typing import TYPE_CHECKING

from afif.garde import normaliser
from afif.graphe import redaction
from afif.plan import fractionnement
from afif.plan.controle import (NOMS_CATEGORIES, NOMS_OUTIL, NOMS_PLAN, ControleLigne, controler_ligne,
                                resumer)
from afif.plan.lecture import SOURCE_ID, PlanLu
from commun.contrats import Citation, EnveloppeOutil, SourceOutil
from commun.llm.sans_ia import message_indisponible
from commun.verificateur import remplir

if TYPE_CHECKING:
    from afif.communication.contrat import ReponseAfif
    from afif.graphe.pipeline import Afif, Tour

journal = logging.getLogger("afif")
TITRE_DU_PLAN = "plan annuel 2026"       # la table de la plateforme s'appelle procurement.plan_2026
NOTE_LECTURE = ("Plan annuel lu en lecture seule dans la base de la plateforme (rôle afif_ro) : la plateforme "
                "n'a pas encore d'outil pour le plan. Les montants cités sont ceux rendus par l'outil des "
                "seuils (procedure_for_amount).")
DEMANDE_PLAN = re.compile(
    r"\bplan\b.{0,20}(2026|annuel|previsionnel|des achats|de passation)|\bplan annuel\b|"
    r"programme (annuel|previsionnel) des (achats|marches)|"
    r"(المخطط|مخطط|الخطه|برنامج|بلان)\s*(السنوي|التقديري|الشراءات|الصفقات|2026)|\bplan 2026\b")

VERDICTS = {
    "conforme": "conforme",
    "plus_stricte": "plus stricte que le minimum de l'article (permise ; à confirmer par le service)",
    "non_conforme": "NON CONFORME",
    "categorie_a_confirmer": "catégorie à choisir par une personne : seuil non contrôlé",
    "indisponible": "outil indisponible : je ne peux pas conclure",
}


def demande_plan(message: str) -> bool:
    """Vrai si le message demande le contrôle du plan annuel (sans LLM)."""
    return DEMANDE_PLAN.search(normaliser(message)) is not None


def enveloppe_plan(plan: PlanLu, controles: list[ControleLigne], as_of: date | None = None) -> EnveloppeOutil:
    """La lecture SQL du plan, sous la forme d'une enveloppe : sa source, sa date d'import, sa note."""
    return EnveloppeOutil(
        tool="plan_2026", notes=[NOTE_LECTURE], appel_id=uuid.uuid4().hex[:12],
        sources=[SourceOutil(source_id=SOURCE_ID, last_success=plan.lu_le, data_as_of=plan.lu_le, state="ok")],
        data={"title": TITRE_DU_PLAN, **({"as_of": as_of.isoformat()} if as_of else {}), "lignes": [{"ref": c.ref, "subject": c.sujet} for c in controles]})


def _citations_uniques(citations: list[Citation]) -> list[Citation]:
    vues: dict[tuple, Citation] = {}
    for c in citations:
        vues.setdefault((c.citation, c.article, c.version), c)
    return list(vues.values())


def _seuil(afif: Afif, tour: Tour, categorie: str, montant: float) -> EnveloppeOutil | None:
    """procedure_for_amount, toujours TTC (Q47) : passé « HT », l'outil comparerait le HT aux seuils TTC."""
    avant = len(tour.enveloppes)
    afif._executer("procedure_for_amount", {"category": categorie, "amount_tnd": montant, "tax": "TTC"}, tour)
    return tour.enveloppes[-1] if len(tour.enveloppes) > avant else None


def chercher_fractionnement(afif: Afif, tour: Tour,
                            controles: list[ControleLigne]) -> list[fractionnement.SignalFractionnement]:
    """Les signaux de fractionnement ; ajoute la citation de l'article s'il y en a (A-BF03)."""
    signaux = []
    for famille, categorie, lignes in fractionnement.groupes_candidats(controles):
        env = _seuil(afif, tour, categorie, fractionnement.total_tnd(lignes))
        if (trouve := fractionnement.signal(famille, categorie, lignes, env)) is not None:
            signaux.append(trouve)
    citations = _citations_uniques(tour.citations)
    if signaux and citations:           # même décret et même version que la règle de l'article 50
        citations.append(citations[0].model_copy(update={"article": fractionnement.ARTICLE, "verifie": False}))
    tour.citations = _citations_uniques(citations)
    return signaux


def controler(afif: Afif, tour: Tour,
              as_of: date | None = None) -> tuple[list[ControleLigne], EnveloppeOutil] | None:
    """Contrôle les lignes ; rend None si le plan est illisible."""
    try:
        plan = afif.lire_plan()
    except Exception:                                                     # noqa: BLE001 - base injoignable
        journal.exception("plan 2026 illisible")
        return None
    controles: list[ControleLigne] = []
    deja: dict[tuple[str, float], EnveloppeOutil | None] = {}     # un seul appel par catégorie et montant
    for ligne in plan.lignes:
        controle = controler_ligne(ligne, None, as_of)
        if controle.categorie_proposee is not None and ligne.montant_tnd is not None:
            cle = (controle.categorie_proposee, ligne.montant_tnd)
            if cle not in deja:
                deja[cle] = _seuil(afif, tour, *cle)
            if deja[cle] is not None:
                controle = controler_ligne(ligne, deja[cle], as_of)
        controles.append(controle)
    env = enveloppe_plan(plan, controles, as_of)
    tour.enveloppes.insert(0, env)
    tour.table.depuis_enveloppe(env)
    tour.citations = _citations_uniques(tour.citations)
    return controles, env


def gabarit(controles: list[ControleLigne], env: EnveloppeOutil, tour: Tour,
            signaux: list[fractionnement.SignalFractionnement] | None = None) -> str:
    """Le texte de la réponse, avec les étiquettes {Fn} (aucun chiffre en clair)."""
    table = tour.table
    resume = resumer(controles)

    def compte(valeur: int, libelle: str) -> str:
        return "{" + table.deriver(env, valeur, libelle, f"compte.{libelle}").id + "}"

    lignes = [
        f"Contrôle du {TITRE_DU_PLAN} (seuils de procédure et calendrier) : "
        f"{compte(resume.lignes, 'lignes contrôlées')} lignes. Lecture TTC : "
        f"{compte(resume.conformes, 'lignes conformes')} conformes, "
        f"{compte(resume.plus_strictes, 'lignes plus strictes que nécessaire')} plus strictes que nécessaire, "
        f"{compte(resume.non_conformes, 'lignes non conformes')} non conformes, "
        f"{compte(resume.categories_a_confirmer, 'lignes sans catégorie')} sans catégorie reconnue. "
        f"{compte(resume.dependent_ht_ttc, 'lignes qui dépendent de HT/TTC')} lignes dépendent de HT/TTC "
        f"(montant HT : TTC à confirmer) ; {compte(resume.dates_incoherentes, 'lignes aux dates incohérentes')} "
        f"lignes ont des dates prévues dans le désordre.",
        "Le plan ne dit pas si ses coûts sont HT ou TTC : chaque ligne est lue TTC (les seuils sont TTC) et la "
        "lecture HT est donnée à côté ; je ne conclus jamais sur un montant HT. La catégorie est proposée "
        "d'après l'intitulé : une personne la confirme.",
    ]
    reference = next((f for f in table.faits if f.appel_id == env.appel_id and f.chemin == "as_of"), None)
    if reference:
        lignes.append(f"Étapes prévues avant le mois du {{{reference.id}}} : "
                      f"{compte(resume.lignes_etapes_passees, 'lignes aux étapes passées')} lignes ; les dates "
                      "réelles ne sont pas rapprochées, je ne dis pas qu'elles sont en retard.")
    for s in signaux or []:
        lignes.append(_signal(s, tour))
    for c in controles:
        lignes.append(_ligne(c, tour))
    return "\n".join(lignes)


def _signal(s: fractionnement.SignalFractionnement, tour: Tour) -> str:
    total = next((f"{{{f.id}}}" for f in tour.table.faits
                  if f.appel_id == s.appel_id and f.chemin == "amount_tnd"), None)
    ensemble = f"ensemble {total} DT lu TTC" if total else "leur total lu TTC"
    return (f"SIGNAL À EXAMINER (fractionnement possible, pas une conclusion) : {', '.join(s.refs)}, même acheteur "
            f"(AFI), même objet proposé « {s.objet} » ({NOMS_CATEGORIES[s.categorie]}) ; {ensemble} → "
            f"{NOMS_OUTIL[s.procedure_total]}, alors que chaque ligne seule reste en dessous. Des sites ou des "
            f"besoins distincts peuvent justifier des lignes séparées : à une personne de juger. {s.correction}")


def _ligne(c: ControleLigne, tour: Tour) -> str:
    texte = f"- {c.ref} « {c.sujet} » : "
    faits = [f for f in tour.table.faits if c.appel_id and f.appel_id == c.appel_id]

    def fait(chemin: str) -> str | None:
        return next((f"{{{f.id}}}" for f in faits if f.chemin == chemin), None)

    if c.categorie_proposee:
        texte += f"{NOMS_CATEGORIES[c.categorie_proposee]} (catégorie proposée)"
    montant = fait("amount_tnd")
    if montant and c.procedure_art50:
        texte += f", {montant} DT lu TTC → {NOMS_OUTIL.get(c.procedure_art50, c.procedure_art50)}"
        mini, maxi = fait("range_tnd.min"), fait("range_tnd.max")
        if mini and maxi:
            texte += f" (fourchette de la procédure simplifiée : {mini} à {maxi} DT TTC)"
    texte += f" ; prévu au plan : {NOMS_PLAN.get(c.procedure_plan, c.procedure_plan)} → {VERDICTS[c.verdict]}."
    if c.lecture_ht:
        texte += f" {c.lecture_ht}"
    if c.anomalies_dates:
        texte += f" Dates prévues : {' ; '.join(c.anomalies_dates)}."
    if c.etapes_passees:
        texte += f" Étapes prévues passées, jusqu'à « {c.etapes_passees[-1]} » : réalisation à confirmer."
    for correction in c.corrections:
        texte += f" {correction}"
    return texte


def chemin_plan(afif: Afif, tour: Tour, debut: float, as_of: date | None = None) -> ReponseAfif:
    resultat = controler(afif, tour, as_of or date.today())
    if resultat is None:
        return afif._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "controle_plan",
                             projet=False)
    controles, env = resultat
    signaux = chercher_fractionnement(afif, tour, controles)
    texte_gabarit = gabarit(controles, env, tour, signaux) + "\n" + redaction.bloc_sources(tour.citations, tour.enveloppes,
                                                                                   "fr")
    texte = remplir(texte_gabarit, tour.table, "fr")
    details = {"resume": resumer(controles, len(signaux)).model_dump(), "lignes": [c.model_dump() for c in controles],
               "fractionnements": [s.model_dump() for s in signaux],
               "lu_le": env.sources[0].data_as_of.isoformat() if env.sources[0].data_as_of else None}
    return afif._reponse(tour, debut, texte, "sans_ia", "controle_plan", projet=True, gabarit=texte_gabarit,
                         details=details)
