"""Fractionnement possible dans le plan 2026 (A-CBF1), par règles fixes, sans LLM.

Des lignes du même acheteur (toutes celles du plan sont de l'AFI), de la même catégorie et du même objet proposé,
dont le TOTAL appelle une procédure plus lourde que chacune seule. Le total est jugé par `procedure_for_amount`
(aucun seuil ici). C'est un SIGNAL pour une personne, jamais une conclusion : des sites ou des besoins distincts
peuvent justifier des lignes séparées.

Référence : article 6 du décret n° 2014-1039, d'après le cahier [06] §2.1 (« prévention du fractionnement
artificiel ») ; le texte de l'article n'est pas vérifié sur le JORT.
"""
from __future__ import annotations

import re
from decimal import Decimal

from pydantic import BaseModel

from afif.garde import normaliser
from afif.plan.controle import RANG_OUTIL, RANG_PLAN, ControleLigne
from commun.contrats import EnveloppeOutil
from commun.verificateur.sources import ETIQUETTES_RANG

ARTICLE = "6"
# Objet proposé d'après l'intitulé arabe normalisé ; l'ordre compte (une mission de contrôle cite les travaux)
FAMILLES: list[tuple[str, str, str]] = [
    ("controle_travaux", r"مهمه.*(مراقبه|متابعه)", "missions de direction, coordination et contrôle de travaux"),
    ("fibre_optique", r"الياف البصريه", "génie civil pour la fibre optique"),
    ("eclairage_public", r"التنوير العمومي", "réseau d'éclairage public"),
    ("etude_amenagement", r"دراسه تهيئه", "études d'aménagement"),
    ("travaux_amenagement", r"اشغال.*تهيئه", "travaux d'aménagement"),
]
NOMS_FAMILLES = {code: nom for code, _, nom in FAMILLES}
CORRECTION = ("PROJET À VALIDER : vérifier l'estimation globale de ce besoin et son allotissement avant de garder "
              f"des lignes séparées (article {ARTICLE} {ETIQUETTES_RANG[1]}, référence donnée par le cahier de "
              "l'assistant ; à vérifier sur l'original).")


class SignalFractionnement(BaseModel):
    famille: str
    objet: str
    categorie: str
    refs: list[str]
    total_tnd: float                   # somme des coûts des lignes, rendue par procedure_for_amount
    procedure_total: str
    article: str = ARTICLE
    correction: str = CORRECTION
    appel_id: str | None = None


def famille_objet(sujet: str) -> str | None:
    texte = normaliser(sujet)
    return next((code for code, motif, _ in FAMILLES if re.search(motif, texte)), None)


def groupes_candidats(controles: list[ControleLigne]) -> list[tuple[str, str, list[ControleLigne]]]:
    """(famille, catégorie, lignes) : au moins deux lignes qui ne sont pas déjà au plus haut rang."""
    haut = RANG_OUTIL["call_for_tenders"]
    groupes: dict[tuple[str, str], list[ControleLigne]] = {}
    for c in controles:
        famille = famille_objet(c.sujet)
        rang_outil, rang_plan = RANG_OUTIL.get(c.procedure_art50), RANG_PLAN.get(c.procedure_plan)
        if famille is None or rang_outil is None or rang_plan is None or haut in (rang_outil, rang_plan):
            continue
        groupes.setdefault((famille, c.categorie_proposee), []).append(c)
    return [(famille, categorie, lignes) for (famille, categorie), lignes in groupes.items() if len(lignes) > 1]


def total_tnd(lignes: list[ControleLigne]) -> float:
    return float(sum(Decimal(str(c.montant_tnd)) for c in lignes))


def signal(famille: str, categorie: str, lignes: list[ControleLigne],
           enveloppe: EnveloppeOutil | None) -> SignalFractionnement | None:
    """Un signal si le total appelle une procédure plus lourde que la plus lourde des lignes seules."""
    if enveloppe is None:
        return None
    procedure = (enveloppe.data or {}).get("procedure")
    if RANG_OUTIL.get(procedure, -1) <= max(RANG_OUTIL[c.procedure_art50] for c in lignes):
        return None
    return SignalFractionnement(famille=famille, objet=NOMS_FAMILLES[famille], categorie=categorie,
                                refs=[c.ref for c in lignes], total_tnd=total_tnd(lignes),
                                procedure_total=procedure, appel_id=enveloppe.appel_id)
