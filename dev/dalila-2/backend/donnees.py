"""Accès aux données de l'AFI. C'est le SEUL endroit qui lit la base.

Règles :
- les chiffres (prix, lots, surfaces, distances) viennent d'ici, jamais du modèle de langue ;
- aucune donnée personnelle ne sort : LOT_PROMOTEUR, LOT_CONTRAT_*, LOT_INV_ID, promoteur_id
  ne sont jamais sélectionnés ;
- chaque fait garde sa source (table, identifiant).

Correspondances déduites le 26/11/2026 en comparant la base à la carte publique
(14 zones, résultat identique sur toutes) — à faire confirmer par l'AFI :
- un lot industriel a LOT_NATURE = 1 ;
- un lot est disponible quand LOT_ETAPE = 1.
Taux de subvention : convention de l'application actuelle (zoneTarifs) :
zone de développement régional ET zone_type 2 → 85 %, zone_type 1 → 65 %, sinon 0.
"""
from __future__ import annotations

import sqlite3
from functools import lru_cache
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "data" / "afi.db"

LOT_INDUSTRIEL = 1          # LOT_NATURE
ETAPE_DISPONIBLE = 1        # LOT_ETAPE
COMMODITES = {1: "aéroport", 2: "port", 3: "gare", 4: "autoroute", 5: "route principale"}
GOUVERNORATS = {
    1: ("Tunis", "تونس"), 2: ("Ariana", "أريانة"), 3: ("Ben Arous", "بن عروس"), 4: ("La Manouba", "منوبة"),
    5: ("Béja", "باجة"), 6: ("Bizerte", "بنزرت"), 7: ("Gabès", "قابس"), 8: ("Gafsa", "قفصة"),
    9: ("Jendouba", "جندوبة"), 10: ("Kairouan", "القيروان"), 11: ("Kasserine", "القصرين"), 12: ("Kébili", "قبلي"),
    13: ("Le Kef", "الكاف"), 14: ("Mahdia", "المهدية"), 15: ("Médenine", "مدنين"), 16: ("Monastir", "المنستير"),
    17: ("Nabeul", "نابل"), 18: ("Sidi Bouzid", "سيدي بوزيد"), 19: ("Siliana", "سليانة"), 20: ("Sfax", "صفاقس"),
    21: ("Sousse", "سوسة"), 22: ("Tataouine", "تطاوين"), 23: ("Tozeur", "توزر"), 24: ("Zaghouan", "زغوان"),
}


def connexion() -> sqlite3.Connection:
    if not BASE.exists():
        raise FileNotFoundError("data/afi.db absent : lancez d'abord scripts/importer_afi_sql.py")
    con = sqlite3.connect(BASE)
    con.row_factory = sqlite3.Row
    return con


def taux_subvention(devreg: int, zone_type: int) -> int:
    if not devreg:
        return 0
    return {2: 85, 1: 65}.get(zone_type, 0)


@lru_cache(maxsize=1)
def zones() -> tuple[dict, ...]:
    """Zones publiques (zone_show = 1) avec leurs lots disponibles et leurs distances."""
    con = connexion()
    lignes = con.execute(f"""
        select z.code_zone id, z.zone_libelle_francais nom_fr, z.zone_libelle_arabe nom_ar, z.gouv_id,
               z.zone_devReg devreg, z.zone_type, z.prixunitaire prix, z.zone_lat lat, z.zone_long lng,
               z.zone_sup_total sup_totale,
               sum(l.LOT_NATURE = {LOT_INDUSTRIEL}) lots_total,
               sum(l.LOT_NATURE = {LOT_INDUSTRIEL} and l.LOT_ETAPE = {ETAPE_DISPONIBLE}) lots_dispo,
               max(case when l.LOT_NATURE = {LOT_INDUSTRIEL} and l.LOT_ETAPE = {ETAPE_DISPONIBLE} then l.LOT_SUP_LOTIS end) plus_grand_lot,
               min(case when l.LOT_NATURE = {LOT_INDUSTRIEL} and l.LOT_ETAPE = {ETAPE_DISPONIBLE} and l.LOT_SUP_LOTIS > 0 then l.LOT_SUP_LOTIS end) plus_petit_lot
        from zones z left join lots l on l.ZONE_ID = z.code_zone
        where z.zone_show = 1 and z.zone_lat <> 0
        group by z.code_zone""").fetchall()
    distances: dict[int, dict[str, float]] = {}
    for r in con.execute("select code_zone, com_id, zc_distance from zone_commodites where com_id between 1 and 5"):
        try:
            distances.setdefault(r["code_zone"], {})[COMMODITES[r["com_id"]]] = float(r["zc_distance"])
        except (TypeError, ValueError):
            pass
    resultat = []
    for r in lignes:
        z = dict(r)
        z["lat"], z["lng"] = float(z["lat"]), float(z["lng"])
        z["lots_total"] = z["lots_total"] or 0
        z["lots_dispo"] = z["lots_dispo"] or 0
        z["gouvernorat"] = GOUVERNORATS.get(z["gouv_id"], ("?", "?"))[0]
        z["taux_subvention"] = taux_subvention(z["devreg"], z["zone_type"])
        z["prix"] = z["prix"] if z["prix"] and z["prix"] < 1000 else None   # une zone a « 2022 » saisi comme prix
        z["prix_subventionne"] = round(z["prix"] * (1 - z["taux_subvention"] / 100)) if z["prix"] and z["taux_subvention"] else z["prix"]
        z["distances_km"] = distances.get(z["id"], {})
        z["source"] = f"afi.sql · zones.code_zone={z['id']}"
        resultat.append(z)
    return tuple(resultat)


def zone(zone_id: int) -> dict | None:
    return next((z for z in zones() if z["id"] == zone_id), None)


def lots_disponibles(zone_id: int, surface_min: float = 0) -> list[dict]:
    """Lots disponibles d'une zone, avec leur contour s'il existe. Aucune donnée personnelle."""
    con = connexion()
    lignes = con.execute(f"""
        select l.LOT_ID id, l.LOT_NUM numero, l.LOT_SUP_LOTIS surface, k.LOT_COORDINATES contour
        from lots l left join lots_kml k on k.ZONE_ID = l.ZONE_ID and k.LOT_NUM = l.LOT_NUM
        where l.ZONE_ID = ? and l.LOT_NATURE = {LOT_INDUSTRIEL} and l.LOT_ETAPE = {ETAPE_DISPONIBLE}
              and l.LOT_SUP_LOTIS >= ?
        order by l.LOT_SUP_LOTIS""", (zone_id, surface_min)).fetchall()
    lots = []
    for r in lignes:
        contour = []
        for point in (r["contour"] or "").split():
            parts = point.split(",")
            if len(parts) >= 2:
                contour.append([float(parts[1]), float(parts[0])])   # KML : lng,lat → [lat, lng]
        lots.append({"id": r["id"], "numero": r["numero"], "surface": r["surface"], "contour": contour,
                     "source": f"afi.sql · lots.LOT_ID={r['id']}"})
    return lots
