"""Les commissions dans la discussion (B35) : règles fixes, sans LLM, appelées par `Afif.repondre()`.

- « Quelle commission est compétente pour… ? », « quel est le seuil de compétence… ? » → référentiel (A-BF05) ;
- « Où en sont les dossiers transmis aux commissions ? » → suivi de chaque dossier (A-BF10, A-BF09).
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

from afif.commissions import suivi
from commun.contrats import Citation

if TYPE_CHECKING:
    from afif.communication.contrat import ReponseAfif
    from afif.graphe.pipeline import Afif, Tour

COMMISSION = re.compile(r"\bcommissions?\b|\bconseil d'administration\b|لجنة|اللجان|مجلس الإدارة|\blajn?a\b",
                        re.IGNORECASE)
REFERENTIEL = re.compile(r"comp[ée]ten|seuils?|quelle commission|laquelle|\br[ôo]les?\b|fondement|diff[ée]rence|confond|"
                         r"qui (?:ouvre|[ée]value|examine|contr[ôo]le)|المختصة|اختصاص|عتب", re.IGNORECASE)
SUIVI = re.compile(r"dossiers?|transmis|transmissions?|r[ée]serves?|suivi|en attente|incomplets?|o[ùu] en (?:est|sont)|"
                   r"ملف|ملفات|إحالة|احترازات", re.IGNORECASE)
CIBLES = {"achats_specifique": re.compile(r"achats|proc[ée]dure simplifi[ée]e|article 5[01]\b|art\. ?5[01]\b|الشراءات",
                                          re.IGNORECASE),
          "ouverture": re.compile(r"ouverture|الفتح|فتح العروض", re.IGNORECASE),
          "evaluation": re.compile(r"[ée]valuation|التقييم", re.IGNORECASE),
          "controle": re.compile(r"contr[ôo]le des march[ée]s|commission de contr[ôo]le|مراقبة", re.IGNORECASE),
          "controle_interne_afi": re.compile(r"interne|secr[ée]tariat", re.IGNORECASE),
          "conseil_administration": re.compile(r"conseil d'administration|passer outre|مجلس الإدارة", re.IGNORECASE)}


def est_question_referentiel(message: str) -> bool:
    return COMMISSION.search(message) is not None and REFERENTIEL.search(message) is not None


def est_question_suivi(message: str) -> bool:
    return COMMISSION.search(message) is not None and SUIVI.search(message) is not None


def _citations(cible: list[str] | None) -> list[Citation]:
    """Les fondements cités par le référentiel : texte et articles du cahier [06], version inconnue (Q15)."""
    citations = []
    for c in suivi.referentiel()["commissions"]:
        if cible and c["id"] not in cible:
            continue
        f = c["fondement"]
        citations.append(Citation(citation=f["texte"], article=", ".join(f["articles"]) or None, verifie=False,
                                  origine=f"referentiel:commissions:{c['id']}", rang=f["rang"]))
    return citations


def repondre_referentiel(afif: Afif, tour: Tour, debut: float) -> ReponseAfif:
    cible = [i for i, motif in CIBLES.items() if motif.search(tour.requete.message)] or None
    texte = suivi.texte_referentiel(cible)
    tour.citations = _citations(cible)
    return afif._reponse(tour, debut, texte, "sans_ia", "commissions", projet=True,
                         details={"commissions": cible or suivi.identifiants(), "seuils_competence": None})


def repondre_suivi(afif: Afif, tour: Tour, debut: float, registre: suivi.RegistreCommissions | None = None
                   ) -> ReponseAfif:
    registre = registre or suivi.RegistreCommissions()
    dossiers = [*suivi.dossiers_demo(), *registre.dossiers()]
    suivis = [suivi.suivre(d, afif.plateforme, afif.aujourd_hui, collecte=tour.enveloppes) for d in dossiers]
    for env in tour.enveloppes:
        tour.table.depuis_enveloppe(env)
    corps = [s.texte.replace("\n" + suivi.PROJET, "") for s in suivis if s.verifie]
    if len(corps) < len(suivis):
        corps.append("Des dossiers ne sont pas présentés : leur suivi n'a pas passé le contrôle.")
    texte = "\n\n".join(corps) + "\n" + suivi.PROJET
    # Les dates et références saisies par une personne sont permises, comme celles de son message (D-BNF1)
    tour.saisies = " ".join(suivi.saisie(d, afif.aujourd_hui) for d in dossiers)
    if any(d.fictif for d in dossiers):
        tour.notes_code.append(suivi.FICTIF)
    return afif._reponse(tour, debut, texte, "sans_ia", "suivi_commissions", projet=True,
                         details={"dossiers": [s.model_dump(mode="json") for s in suivis]})
