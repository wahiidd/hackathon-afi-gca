"""Contrôle de chaque ligne du plan 2026 (A-BF04, A-CBF1), par règles fixes, sans LLM.

Pour chaque ligne :
1. catégorie de l'article 50 **proposée** d'après l'intitulé (travaux, études, fournitures, informatique) ;
   une personne la confirme (architecture.md §9.1) ;
2. procédure exigée : `procedure_for_amount` (règle fixe de la plateforme), sur le coût lu comme TTC ;
3. comparaison avec la procédure prévue au plan : conforme, plus stricte que nécessaire (permise), ou non
   conforme (correction proposée, « PROJET À VALIDER », avec l'article) ;
4. HT/TTC (décision Q47) : le plan ne dit pas si ses coûts sont HT ou TTC. On ne passe JAMAIS le coût à l'outil
   comme HT (l'outil compare alors le HT aux seuils TTC sans le convertir). Lecture HT : le TTC est toujours plus
   élevé que le HT ; la conclusion ne tient donc que si elle ne peut pas changer quand le montant monte
   (appel d'offres déjà exigé, ou procédure ordinaire prévue). Sinon : « montant HT : TTC à confirmer » ;
5. dates prévues : les étapes doivent se suivre dans l'ordre du fichier du plan (règle interne de l'AFI).

Afif ne corrige rien lui-même (A-BF18) : chaque correction est un « PROJET À VALIDER ».
"""
from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel

from afif.garde import normaliser
from afif.plan.lecture import LignePlan
from afif.plan.rapprochement import Rapprochement
from commun.contrats import EnveloppeOutil
from commun.verificateur.sources import ETIQUETTES_RANG

Verdict = Literal["conforme", "plus_stricte", "non_conforme", "categorie_a_confirmer", "indisponible"]

# Ordre des étapes, comme la plateforme les lit dans le fichier du plan (pipelines/sources/procurement_files.py)
ETAPES_AO = ["specs", "announcement", "opening", "purchasing_committee", "referral_procurement_committee",
             "procurement_committee_answer", "publication", "notification", "start"]
ETAPES_CONSULTATION = ["specs", "announcement", "opening", "purchasing_committee", "referral_ceo", "ceo_opinion",
                       "publication", "notification", "start"]
NOMS_ETAPES = {
    "specs": "cahier des charges", "announcement": "annonce", "opening": "ouverture des plis",
    "purchasing_committee": "commission d'achats", "referral_procurement_committee": "envoi à la commission "
    "des marchés", "procurement_committee_answer": "avis de la commission des marchés",
    "referral_ceo": "envoi au directeur général", "ceo_opinion": "avis du directeur général",
    "publication": "publication des résultats", "notification": "notification", "start": "démarrage",
}

# Rang des procédures : plus le rang est haut, plus la procédure est lourde
RANG_OUTIL = {"below_simplified_range": 0, "simplified": 1, "call_for_tenders": 2}
RANG_PLAN = {"consultation": 0, "simplified": 1, "ordinary": 2}
NOMS_PLAN = {"consultation": "consultation", "simplified": "appel d'offres en procédure simplifiée",
             "ordinary": "appel d'offres ordinaire"}
NOMS_OUTIL = {"below_simplified_range": "montant sous la fourchette de la procédure simplifiée",
              "simplified": "procédure simplifiée", "call_for_tenders": "appel d'offres"}
NOMS_CATEGORIES = {"works": "Travaux", "it_studies_supplies": "Études et fournitures informatiques",
                   "supplies_other": "Fournitures (autres secteurs)", "studies_other": "Études (autres secteurs)"}

# Catégorie proposée d'après l'intitulé arabe (normalisé : sans voyelles, ة → ه, أ/إ → ا). L'ordre compte.
REGLES_CATEGORIE: list[tuple[str, str, str]] = [
    ("it_studies_supplies", r"اعلامي|برمجي|حاسوب|منظومه", "intitulé informatique (« إعلامية », « منظومة »…)"),
    ("studies_other", r"\bمهمه\b.*(مراقبه|متابعه|تنسيق|اداره)",
     "mission de direction, coordination et contrôle de travaux : prestation intellectuelle, lue comme une étude"),
    ("studies_other", r"دراسه|دراسات", "intitulé « دراسة » (étude)"),
    ("works", r"اشغال|انجاز|بناء|تهيئه|تركيز", "intitulé « أشغال / إنجاز / تهيئة / تركيز » (travaux)"),
    ("supplies_other", r"اقتناء|تزويد|معدات|لوازم", "intitulé « اقتناء / تزويد » (fournitures)"),
]

LECTURE_HT_STABLE = "Si le coût est HT, le TTC est plus élevé : la conclusion ne change pas."
LECTURE_HT_A_CONFIRMER = ("Montant HT : TTC à confirmer. Si le coût est HT, le TTC est plus élevé et peut "
                          "changer la procédure exigée.")
CORRECTION_DATES = ("PROJET À VALIDER : revoir le calendrier prévu de cette ligne (ordre des étapes du fichier du "
                    f"plan {ETIQUETTES_RANG[3]} ; aucun article cité).")
CORRECTION_REELLES = ("PROJET À VALIDER : confirmer le rapprochement, puis mettre à jour le calendrier prévu de cette "
                      f"ligne d'après les dates du tableau de suivi {ETIQUETTES_RANG[5]}.")
CORRECTION_PASSEES = ("PROJET À VALIDER : confirmer la réalisation de ces étapes ou les reprogrammer "
                      f"{ETIQUETTES_RANG[5]}.")


class ControleLigne(BaseModel):
    id: str
    ref: str                                   # « AO-3 » ou « CS-2 » : libellé de la ligne
    sujet: str
    code_zone: str | None = None
    montant_tnd: float | None = None           # coût du plan × 1000, envoyé à l'outil (le montant cité est le sien)
    categorie_proposee: str | None = None
    motif_categorie: str
    categorie_a_confirmer: bool = True         # toujours : une personne confirme (architecture.md §9.1)
    procedure_plan: str
    procedure_art50: str | None = None         # réponse de procedure_for_amount, lecture TTC
    fourchette: dict | None = None             # range_tnd de l'outil
    verdict: Verdict
    depend_ht_ttc: bool = False
    lecture_ht: str | None = None
    anomalies_dates: list[str] = []
    etapes_passees: list[str] = []             # prévues avant le mois de la date de référence
    mois_prevus: dict[str, str | None] = {}
    anomalies_import: list[str] = []           # relevées par la plateforme à l'import (hors HT/TTC, dit partout)
    corrections: list[str] = []                # chacune commence par « PROJET À VALIDER »
    article: str | None = None
    appel_id: str | None = None                # l'appel de procedure_for_amount qui donne les chiffres
    rapprochement: Rapprochement | None = None # avec le tableau de suivi des appels d'offres (rapprochement.py)


def ref_ligne(ligne: LignePlan) -> str:
    return f"{'AO' if ligne.sheet == 'ao' else 'CS'}-{ligne.row_no}"


def procedure_du_plan(ligne: LignePlan) -> str:
    if ligne.sheet == "consultation":
        return "consultation"
    return ligne.procedure or "inconnue"


def proposer_categorie(sujet: str) -> tuple[str | None, str]:
    texte = normaliser(sujet)
    for categorie, motif, raison in REGLES_CATEGORIE:
        if re.search(motif, texte):
            return categorie, raison
    return None, "intitulé non reconnu : catégorie à choisir par une personne"


def anomalies_dates(ligne: LignePlan) -> list[str]:
    """Les étapes prévues avant une étape qui devrait les précéder (ordre du fichier du plan)."""
    etapes = ETAPES_CONSULTATION if ligne.sheet == "consultation" else ETAPES_AO
    anomalies: list[str] = []
    precedentes: list[tuple[str, str]] = []
    for etape in etapes:
        mois = (ligne.planned.get(etape) or {}).get("month")
        if not mois:
            continue
        plus_tardives = [p for p, m in precedentes if m > mois]
        if plus_tardives:
            anomalies.append(f"« {NOMS_ETAPES[etape]} » est prévu(e) avant « {NOMS_ETAPES[plus_tardives[-1]]} »")
        precedentes.append((etape, mois))
    return anomalies


def etapes_passees(ligne: LignePlan, as_of: date | None) -> list[str]:
    """Les étapes prévues dans un mois antérieur à celui de `as_of` (les dates réelles ne sont pas rapprochées)."""
    if as_of is None:
        return []
    mois_courant = as_of.replace(day=1).isoformat()
    etapes = ETAPES_CONSULTATION if ligne.sheet == "consultation" else ETAPES_AO
    return [NOMS_ETAPES[e] for e in etapes
            if (mois := (ligne.planned.get(e) or {}).get("month")) and mois < mois_courant]


def controler_ligne(ligne: LignePlan, enveloppe: EnveloppeOutil | None,
                    as_of: date | None = None) -> ControleLigne:
    categorie, motif = proposer_categorie(ligne.subject)
    plan = procedure_du_plan(ligne)
    commun = dict(id=ligne.id, ref=ref_ligne(ligne), sujet=ligne.subject, code_zone=ligne.code_zone,
                  montant_tnd=ligne.montant_tnd, categorie_proposee=categorie, motif_categorie=motif,
                  procedure_plan=plan, anomalies_dates=anomalies_dates(ligne),
                  etapes_passees=etapes_passees(ligne, as_of),
                  mois_prevus={e: (v or {}).get("month") for e, v in ligne.planned.items()},
                  anomalies_import=[i for i in ligne.issues if not i.startswith("cost: excl./incl. tax")])
    corrections = [CORRECTION_DATES] if commun["anomalies_dates"] else []
    if commun["etapes_passees"]:
        corrections.append(CORRECTION_PASSEES)
    if categorie is None or ligne.montant_tnd is None:
        return ControleLigne(**commun, verdict="categorie_a_confirmer", corrections=corrections)
    if enveloppe is None:
        return ControleLigne(**commun, verdict="indisponible", corrections=corrections)

    data = enveloppe.data or {}
    procedure = data.get("procedure")
    article = str(((data.get("rule") or {}).get("article")) or "") or None
    rang_outil, rang_plan = RANG_OUTIL.get(procedure), RANG_PLAN.get(plan)
    if rang_outil is None or rang_plan is None:
        verdict: Verdict = "indisponible"
    elif rang_plan == rang_outil:
        verdict = "conforme"
    elif rang_plan > rang_outil:
        verdict = "plus_stricte"
    else:
        verdict = "non_conforme"
        corrections.insert(0, f"PROJET À VALIDER : prévoir « {NOMS_OUTIL[procedure]} » au lieu de "
                              f"« {NOMS_PLAN[plan]} » (article {article} {ETIQUETTES_RANG[1]}).")
    # Lecture HT : le TTC est plus élevé ; seule une procédure déjà au plus haut rang ne peut pas changer
    depend = rang_outil is not None and rang_plan is not None and rang_outil < 2 and rang_plan < 2
    return ControleLigne(**commun, procedure_art50=procedure, fourchette=data.get("range_tnd"), verdict=verdict,
                         depend_ht_ttc=depend, lecture_ht=LECTURE_HT_A_CONFIRMER if depend else LECTURE_HT_STABLE,
                         corrections=corrections, article=article, appel_id=enveloppe.appel_id)


class ResumeControle(BaseModel):
    lignes: int
    conformes: int
    plus_strictes: int
    non_conformes: int
    categories_a_confirmer: int
    indisponibles: int
    dependent_ht_ttc: int
    dates_incoherentes: int
    lignes_etapes_passees: int = 0
    signaux_fractionnement: int = 0


def resumer(controles: list[ControleLigne], signaux: int = 0) -> ResumeControle:
    def compter(verdict: str) -> int:
        return sum(1 for c in controles if c.verdict == verdict)
    return ResumeControle(lignes=len(controles), conformes=compter("conforme"), plus_strictes=compter("plus_stricte"),
                          non_conformes=compter("non_conforme"), categories_a_confirmer=compter("categorie_a_confirmer"),
                          indisponibles=compter("indisponible"),
                          dependent_ht_ttc=sum(1 for c in controles if c.depend_ht_ttc),
                          dates_incoherentes=sum(1 for c in controles if c.anomalies_dates),
                          lignes_etapes_passees=sum(1 for c in controles if c.etapes_passees),
                          signaux_fractionnement=signaux)
