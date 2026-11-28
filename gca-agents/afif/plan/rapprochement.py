"""Rapprochement des lignes du plan 2026 avec le tableau de suivi des appels d'offres (A-CBF1), sans LLM.

La plateforme ne donne PAS de clé commune (le tableau de suivi n'a pas le numéro de ligne du plan). On ne rapproche
donc que sans ambiguïté : même zone, même nature de besoin (travaux, étude, mission de contrôle, acquisition) et même
famille d'objet, avec UNE seule ligne du plan et UN seul appel d'offres (les lots d'une même référence comptent pour
un). Sinon la ligne est « non rapproché », avec le motif : on ne devine jamais. Chaque rapprochement reste une
proposition qu'une personne confirme.

Pour une ligne rapprochée, on compare les mois prévus aux dates du tableau de suivi (`tender_deadlines`) :
annonce ↔ publication TUNEPS (`tuneps_date`), ouverture des plis ↔ `opening_at`. Les autres étapes du plan n'ont pas
de colonne équivalente sûre : elles ne sont pas comparées.

    rapprocher(lignes_du_plan, donnees_tender_deadlines)["ao-1"]   # Rapprochement(statut="rapproche", ...)
"""
from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel

from afif.garde import normaliser
from afif.plan.lecture import LignePlan

# (étape du plan, colonne du tableau de suivi)
COMPARAISONS = (("announcement", "tuneps_date"), ("opening", "opening_at"))
NATURES = (("mission", r"^مهمه"), ("etude", r"^(ال)?دراسه"), ("acquisition", r"^(اقتناء|تزويد|تنظيم|تامين)"),
           ("travaux", r"^(اشغال|انجاز)"))
REFERENCE = re.compile(r"\d{1,2}/20\d{2}")

HORS_SUIVI = "consultation : le tableau de suivi ne suit que les appels d'offres"
SANS_ZONE = "zone non reconnue dans l'intitulé de la ligne"
SANS_NATURE = "nature du besoin non reconnue dans l'intitulé"
AUCUN = "aucun appel d'offres suivi de même zone et de même objet"
PLUSIEURS_AO = "plusieurs appels d'offres possibles : à rapprocher par une personne"
PLUSIEURS_LIGNES = "plusieurs lignes du plan pour la même zone et le même objet : à rapprocher par une personne"


class EcartDate(BaseModel):
    """Une date du tableau de suivi qui n'est pas dans le mois prévu au plan."""
    etape: str                                  # announcement | opening
    mois_prevu: str                             # « 2026-03-01 »
    date_reelle: date
    colonne: str
    row_no: int
    sens: Literal["avant", "apres"]


class Rapprochement(BaseModel):
    statut: Literal["rapproche", "non_rapproche"]
    motif: str | None = None
    lignes_ao: list[int] = []                   # row_no du tableau de suivi
    refs_ao: list[str] = []
    ecarts: list[EcartDate] = []
    sans_date_reelle: list[str] = []            # étapes dont le mois prévu est passé, sans date saisie
    dates_rendues: bool = True                  # faux si la plateforme ne rend pas les dates brutes
    a_confirmer: bool = True


def cle(sujet: str, code_zone: str | None) -> tuple[str, str, str | None] | None:
    """(zone, nature, famille d'objet) ; None si la zone ou la nature manque."""
    from afif.plan.fractionnement import famille_objet        # ici : fractionnement importe controle, qui importe ce module

    texte = normaliser(sujet or "").strip()
    nature = next((code for code, motif in NATURES if re.search(motif, texte)), None)
    return (code_zone, nature, famille_objet(sujet)) if code_zone and nature else None


def reference(ao: dict) -> str | None:
    """La référence « n°/année », sans la mention du lot."""
    m = REFERENCE.search(ao.get("ref") or "")
    return m.group() if m else None


def _comparer(ligne: LignePlan, rangs: list[dict], as_of: date | None) -> tuple[list[EcartDate], list[str]]:
    ecarts: dict[tuple[str, date], EcartDate] = {}
    sans_date: list[str] = []
    for etape, colonne in COMPARAISONS:
        mois = (ligne.planned.get(etape) or {}).get("month")
        if not mois or not all(colonne in r for r in rangs):
            continue
        prevu = date.fromisoformat(mois[:10]).replace(day=1)
        reelles = [(date.fromisoformat(r[colonne][:10]), r["row_no"]) for r in rangs if r.get(colonne)]
        if not reelles:
            if as_of and prevu < as_of.replace(day=1):
                sans_date.append(etape)
            continue
        for reelle, row_no in reelles:
            if (reelle.year, reelle.month) != (prevu.year, prevu.month):
                ecarts.setdefault((etape, reelle), EcartDate(
                    etape=etape, mois_prevu=prevu.isoformat(), date_reelle=reelle, colonne=colonne, row_no=row_no,
                    sens="apres" if reelle > prevu else "avant"))
    return list(ecarts.values()), sans_date


def rapprocher(lignes: list[LignePlan], suivi: list[dict], as_of: date | None = None) -> dict[str, Rapprochement]:
    """Une réponse par ligne du plan : {id de la ligne: Rapprochement}."""
    par_cle: dict[tuple, dict[str, list[dict]]] = {}
    for ao in suivi:
        if (k := cle(ao.get("subject"), ao.get("code_zone"))) is not None:
            par_cle.setdefault(k, {}).setdefault(reference(ao) or f"ligne {ao['row_no']}", []).append(ao)
    cles = {x.id: cle(x.subject, x.code_zone) for x in lignes if x.sheet == "ao"}
    sortie: dict[str, Rapprochement] = {}
    for ligne in lignes:
        k = cles.get(ligne.id)
        candidats = par_cle.get(k, {}) if k else {}
        if ligne.sheet != "ao":
            motif = HORS_SUIVI
        elif not ligne.code_zone:
            motif = SANS_ZONE
        elif k is None:
            motif = SANS_NATURE
        elif not candidats:
            motif = AUCUN
        elif len(candidats) > 1:
            motif = PLUSIEURS_AO
        elif list(cles.values()).count(k) > 1:
            motif = PLUSIEURS_LIGNES
        else:
            motif = None
        if motif:
            sortie[ligne.id] = Rapprochement(statut="non_rapproche", motif=motif)
            continue
        rangs = next(iter(candidats.values()))
        ecarts, sans_date = _comparer(ligne, rangs, as_of)
        sortie[ligne.id] = Rapprochement(
            statut="rapproche", lignes_ao=[r["row_no"] for r in rangs],
            refs_ao=sorted({reference(r) for r in rangs} - {None}), ecarts=ecarts, sans_date_reelle=sans_date,
            dates_rendues=all(colonne in r for r in rangs for _, colonne in COMPARAISONS))
    return sortie
