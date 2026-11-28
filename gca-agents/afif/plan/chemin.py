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
from afif.plan import fractionnement, rapprochement
from afif.plan.controle import (CORRECTION_REELLES, NOMS_CATEGORIES, NOMS_ETAPES, NOMS_OUTIL, NOMS_PLAN,
                                ControleLigne, controler_ligne, resumer)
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
NOTE_RAPPROCHEMENT = ("Rapprochement du plan avec le tableau de suivi : aucune clé commune ; proposé seulement quand "
                      "la zone, la nature et l'objet désignent une seule ligne et un seul appel d'offres, à confirmer "
                      "par une personne.")
SUIVI_ILLISIBLE = ("Rapprochement avec le suivi des appels d'offres impossible : l'outil de suivi ne répond pas.")
# colonne du tableau de suivi -> (mois prévu déclaré sur l'enveloppe du plan, libellés)
ETAPES_RAPPROCHEES = {"announcement": ("mois_annonce", "annonce", "publication TUNEPS"),
                      "opening": ("mois_ouverture", "ouverture des plis", "ouverture des plis au suivi")}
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


def _mois_prevus(c: ControleLigne) -> dict:
    """Les mois prévus comparés au suivi, écrits « MM/AAAA » (le plan ne donne que le mois)."""
    return {champ: f"{mois[5:7]}/{mois[:4]}" for etape, (champ, _, _) in ETAPES_RAPPROCHEES.items()
            if (mois := c.mois_prevus.get(etape))}


def enveloppe_plan(plan: PlanLu, controles: list[ControleLigne], as_of: date | None = None) -> EnveloppeOutil:
    """La lecture SQL du plan, sous la forme d'une enveloppe : sa source, sa date d'import, sa note."""
    return EnveloppeOutil(
        tool="plan_2026", notes=[NOTE_LECTURE], appel_id=uuid.uuid4().hex[:12],
        sources=[SourceOutil(source_id=SOURCE_ID, last_success=plan.lu_le, data_as_of=plan.lu_le, state="ok")],
        data={"title": TITRE_DU_PLAN, **({"as_of": as_of.isoformat()} if as_of else {}), "lignes": [{"ref": c.ref, "subject": c.sujet, **_mois_prevus(c)} for c in controles]})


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


def rapprocher_suivi(afif: Afif, tour: Tour, controles: list[ControleLigne],
                     as_of: date) -> EnveloppeOutil | None:
    """Rapproche chaque ligne du tableau de suivi (tender_deadlines) ; None si l'outil ne répond pas."""
    avant = len(tour.enveloppes)
    afif._executer("tender_deadlines", {}, tour)
    if len(tour.enveloppes) == avant:
        return None
    env = tour.enveloppes[-1]
    resultats = rapprochement.rapprocher(afif.lire_plan().lignes, env.data, as_of)
    for c in controles:
        c.rapprochement = resultats.get(c.id)
        if c.rapprochement and (c.rapprochement.ecarts or c.rapprochement.sans_date_reelle):
            c.corrections.append(CORRECTION_REELLES)
    return env


def resumer_rapprochement(controles: list[ControleLigne]) -> dict:
    faits = [c.rapprochement for c in controles if c.rapprochement]
    return {"rapprochees": sum(r.statut == "rapproche" for r in faits),
            "non_rapprochees": sum(r.statut == "non_rapproche" for r in faits),
            "avec_ecarts": sum(bool(r.ecarts or r.sans_date_reelle) for r in faits)}


def _rapprochement(c: ControleLigne, tour: Tour, plan_env: EnveloppeOutil, suivi: EnveloppeOutil,
                   rang_plan: int) -> str:
    r = c.rapprochement
    if r.statut == "non_rapproche":
        return f" Suivi des appels d'offres : non rapproché ({r.motif})."
    rangs = {ao["row_no"]: i for i, ao in enumerate(suivi.data)}

    def fait(row_no: int, colonne: str) -> str | None:
        return next((f"{{{f.id}}}" for f in tour.table.faits
                     if f.appel_id == suivi.appel_id and f.chemin == f"[{rangs[row_no]}].{colonne}"), None)

    def mois(etape: str) -> str:
        champ = ETAPES_RAPPROCHEES[etape][0]
        return "{" + tour.table.ajouter(plan_env, f"lignes[{rang_plan}].{champ}", "mois prévu au plan").id + "}"

    ref = fait(r.lignes_ao[0], "ref")
    nom = f"du n° {ref}" if ref else "d'une ligne sans référence"
    lots = " (plusieurs lots)" if len(r.lignes_ao) > 1 else ""
    sujet = "{" + tour.table.ajouter(suivi, f"[{rangs[r.lignes_ao[0]]}].subject", "objet au tableau de suivi").id + "}"
    texte = f" Suivi des appels d'offres : rapproché {nom}{lots} « {sujet} » (à confirmer par une personne)"
    morceaux = []
    for e in r.ecarts:
        _, prevu, reel = ETAPES_RAPPROCHEES[e.etape]
        sens = "après" if e.sens == "apres" else "avant"
        morceaux.append(f"{prevu} prévue en {mois(e.etape)}, {reel} le {fait(e.row_no, e.colonne)} "
                        f"({sens} le mois prévu)")
    for etape in r.sans_date_reelle:
        morceaux.append(f"{NOMS_ETAPES[etape]} prévu(e) en {mois(etape)}, aucune date saisie au tableau de suivi")
    if not r.dates_rendues:
        morceaux.append("dates non rendues par la plateforme : non comparées")
    elif not morceaux:
        morceaux.append("aucun écart relevé sur l'annonce et l'ouverture des plis")
    return texte + " : " + " ; ".join(morceaux) + "."


def gabarit(controles: list[ControleLigne], env: EnveloppeOutil, tour: Tour,
            signaux: list[fractionnement.SignalFractionnement] | None = None,
            suivi: EnveloppeOutil | None = None) -> str:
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
                      f"{compte(resume.lignes_etapes_passees, 'lignes aux étapes passées')} lignes ; seules "
                      "l'annonce et l'ouverture des plis des lignes rapprochées sont comparées aux dates réelles, "
                      "je ne dis pas que les autres étapes sont en retard.")
    if suivi is None:
        lignes.append(SUIVI_ILLISIBLE)
    else:
        r = resumer_rapprochement(controles)
        lignes.append(f"{NOTE_RAPPROCHEMENT} {compte(r['rapprochees'], 'lignes rapprochées')} lignes rapprochées, "
                      f"{compte(r['non_rapprochees'], 'lignes non rapprochées')} non rapprochées ; "
                      f"{compte(r['avec_ecarts'], 'lignes aux dates différentes ou absentes')} lignes "
                      "rapprochées ont des dates du suivi différentes du calendrier prévu, ou absentes après le mois prévu.")
    for s in signaux or []:
        lignes.append(_signal(s, tour))
    for i, c in enumerate(controles):
        suite = _rapprochement(c, tour, env, suivi, i) if suivi and c.rapprochement else ""
        lignes.append(_ligne(c, tour, suite))
    return "\n".join(lignes)


def _signal(s: fractionnement.SignalFractionnement, tour: Tour) -> str:
    total = next((f"{{{f.id}}}" for f in tour.table.faits
                  if f.appel_id == s.appel_id and f.chemin == "amount_tnd"), None)
    ensemble = f"ensemble {total} DT lu TTC" if total else "leur total lu TTC"
    return (f"SIGNAL À EXAMINER (fractionnement possible, pas une conclusion) : {', '.join(s.refs)}, même acheteur "
            f"(AFI), même objet proposé « {s.objet} » ({NOMS_CATEGORIES[s.categorie]}) ; {ensemble} → "
            f"{NOMS_OUTIL[s.procedure_total]}, alors que chaque ligne seule reste en dessous. Des sites ou des "
            f"besoins distincts peuvent justifier des lignes séparées : à une personne de juger. {s.correction}")


def _ligne(c: ControleLigne, tour: Tour, suivi: str = "") -> str:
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
    texte += suivi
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
    suivi = rapprocher_suivi(afif, tour, controles, as_of or date.today())
    texte_gabarit = gabarit(controles, env, tour, signaux, suivi) + "\n" + redaction.bloc_sources(tour.citations, tour.enveloppes,
                                                                                   "fr")
    texte = remplir(texte_gabarit, tour.table, "fr")
    details = {"resume": resumer(controles, len(signaux)).model_dump(), "lignes": [c.model_dump() for c in controles],
               "fractionnements": [s.model_dump() for s in signaux],
               "rapprochement": resumer_rapprochement(controles) if suivi else None,
               "lu_le": env.sources[0].data_as_of.isoformat() if env.sources[0].data_as_of else None}
    return afif._reponse(tour, debut, texte, "sans_ia", "controle_plan", projet=True, gabarit=texte_gabarit,
                         details=details)
