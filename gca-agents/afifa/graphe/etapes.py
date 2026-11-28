"""B08 : visite déterministe des zones citées, contrat architecture.md §7.2.

Les textes utilisent exclusivement les faits de la table ; les coordonnées viennent
des outils. Aucun appel réseau ou LLM. Les identifiants rendus servent à publier
aussi les faits utilisés uniquement dans la visite.
"""
from __future__ import annotations

import math
import re
from typing import TYPE_CHECKING

from commun.verificateur import GabaritInvalide, remplir

if TYPE_CHECKING:
    from afifa.graphe.pipeline import Tour

ZONE = re.compile(r"\[\[ZONE:([^:\[\]]+):[^\[\]]+\]\]")
# Anomalies connues de la source AFI, y compris dans les anciennes fixtures sans location_ok.
# Voir afi-data-platform/AGENTS.md §8. À retirer lorsque la source sera corrigée.
COORDONNEES_ERRONEES = {"930904", "931303"}
TEXTES = {
    "fr": ("prix {v}", "{v} lots libres", "plus grand lot libre {v}", "Données chiffrées indisponibles"),
    "en": ("price {v}", "{v} free plots", "largest free plot {v}", "Figures unavailable"),
    "ar": ("السعر {v}", "{v} مقاسم شاغرة", "أكبر مقسم شاغر {v}", "المعطيات الرقمية غير متوفرة"),
}


def _zones(tour: Tour) -> dict[str, dict]:
    zones = {}
    # Les résultats du tour priment sur les données relues en mémoire.
    for env in tour.memoire + tour.enveloppes:
        if not isinstance(env.data, dict):
            continue
        donnees = env.data
        lignes = (donnees.get("zones") or []) if env.tool == "search_zones" else []
        if env.tool == "score_inputs":
            lignes = donnees.get("candidates") or []
        if env.tool == "zone_details" and isinstance(donnees.get("zone"), dict):
            zone = dict(donnees["zone"])
            if donnees.get("location_ok") is False:
                zone["location_ok"] = False
            lignes = [zone]
        for zone in lignes:
            if isinstance(zone, dict) and zone.get("code_zone") is not None:
                code = str(zone["code_zone"])
                copie = dict(zone)
                if zones.get(code, {}).get("location_ok") is False:
                    copie["location_ok"] = False
                zones[code] = copie
    return zones


def _position(code: str, zone: dict) -> list | None:
    if code in COORDONNEES_ERRONEES or zone.get("location_ok") is False:
        return None
    lat, lon = zone.get("lat"), zone.get("lon")
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in (lat, lon)):
        return None
    return [lat, lon] if -90 <= lat <= 90 and -180 <= lon <= 180 else None


def construire_etapes(tour: Tour, message: str) -> tuple[list[dict], set[str]]:
    """Une étape par zone connue, dans l'ordre du message, cinq au plus."""
    zones = _zones(tour)
    langue = tour.langue.code if tour.langue.code in TEXTES else "fr"
    libelles = TEXTES[langue]
    etapes, utilises, vus = [], set(), set()
    for code in ZONE.findall(message):
        entite = "zone:" + code
        if code in vus or code not in zones or entite not in tour.table.entites:
            continue
        vus.add(code)
        morceaux, objets = [], []
        position = _position(code, zones[code])
        for cle, modele in zip(("price_m2", "lots_available", "largest_available_m2"), libelles):
            try:
                fait = tour.table.trouver(entite, cle)
            except GabaritInvalide:
                continue
            valeur = remplir("{" + fait.id + "}", tour.table, langue)
            if fait.unite:
                valeur += " " + fait.unite
            utilises.add(fait.id)
            morceaux.append(modele.format(v=valeur))
            if cle == "price_m2":
                objet = {"type": "etiquette", "texte": valeur}
                if position is not None:
                    objet["position"] = position.copy()
                objets.append(objet)
        camera = {"mode": "cadrer", "zoom": 13, "inclinaison": 0, "duree_ms": 1800}
        if position is not None:
            camera["position"] = position
        nom = tour.table.entites[entite].nom
        etapes.append({"n": len(etapes) + 1, "cible": {"type": "zone", "code_zone": code},
                       "camera": camera, "mise_en_evidence": [{"type": "zone", "id": code, "style": "halo"}],
                       "objets": objets, "note": nom + " : " + "; ".join(morceaux or [libelles[3]]) + ".",
                       "choix": [], "avancer": "auto"})
        if len(etapes) == 5:
            break
    if etapes and tour.choix:
        etapes[-1]["choix"] = list(tour.choix)
        etapes[-1]["avancer"] = "choix"
    return etapes, utilises
