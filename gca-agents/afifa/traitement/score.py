"""B13 : score indicatif calculé, jamais une autorisation d'implantation.

Les poids et le seuil viennent de config/score.yaml. Les preuves gardent le chemin
et la valeur des données d'outil. Un besoin non précisé ou une donnée absente
reste inconnu (aucun point acquis, sans renormalisation du total).
"""
from __future__ import annotations

import math

from commun.config import Score


def _nombre(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def _score(zone, chemin, industriel, config, besoin):
    criteres = []
    def critere(code, fraction=None, explication="Donnée ou besoin inconnu", cles=()):
        poids = config.criteres[code].points
        criteres.append({"code": code, "points": round(poids * fraction, 2) if fraction is not None else 0,
                        "max": poids, "etat": "inconnu" if fraction is None else "connu",
                        "explication": explication, "preuves": [
                            {"chemin": chemin + "." + k, "valeur": zone.get(k)} for k in cles]})
    if zone.get('banned') is True:
        critere('activite_permise', 0, "Interdiction signalée par le cahier ; article à consulter", ('banned','ban_rule','ban_article'))
    elif zone.get('has_zone_spec') is True and zone.get('banned') is False:
        critere('activite_permise', 1, "Pas d'interdiction relevée dans le cahier disponible ; validation AFI requise", ('has_zone_spec','banned'))
    else:
        critere('activite_permise', explication="Compatibilité de l'activité inconnue : cahier ou verdict absent")
    critere('nature_du_lieu', None if industriel is None else int(industriel),
            "Zone industrielle AFI" if industriel else "Lieu non industriel" if industriel is False else "Nature du lieu inconnue")
    criteres[-1]['preuves'] = [{"chemin": chemin + ('.code_zone' if zone.get('code_zone') else '.industrial_ok'),
                               "valeur": zone.get('code_zone', industriel)}]
    surface = besoin.get('surface_m2')
    disponible = zone.get('largest_available_m2')
    if _nombre(surface) and surface > 0 and _nombre(disponible):
        critere('surface', min(1, disponible / surface), "Plus grand lot libre comparé à la surface demandée",
                ('largest_available_m2',))
    elif zone.get('lots_available') == 0 and _nombre(surface) and surface > 0:
        critere('surface', 0, "Aucun lot libre", ('lots_available',))
    else:
        critere('surface')
    # score_inputs fournit des commodités en texte sans type ni distance numérique
    # fiable vers l'accès demandé. La distance au lieu visé n'est pas celle au port.
    critere('acces_demande', explication="Accès non évalué : besoin ou distance structurée vers cet accès indisponible")
    regional = zone.get('regional_dev')
    if isinstance(regional, bool):
        critere('aides', int(regional), "Zone de développement régional ; éligibilité de l'aide à confirmer"
                if regional else "Zone hors développement régional", ('regional_dev',))
    else:
        critere('aides', explication="Statut de développement régional inconnu")
    prix, budget = zone.get('price_m2'), besoin.get('budget_m2')
    if _nombre(prix) and _nombre(budget):
        critere('prix', int(prix <= budget), "Prix unitaire comparé au budget par mètre carré", ('price_m2',))
    else:
        critere('prix', explication="Prix ou budget par mètre carré inconnu")
    elimine = zone.get('banned') is True and config.criteres['activite_permise'].eliminatoire
    valeur = 0 if elimine else round(sum(c['points'] for c in criteres), 2)
    return {"valeur": valeur, "sur": sum(c.points for c in config.criteres.values()),
            "niveau": "faible" if valeur < config.seuil_reorientation else "favorable",
            "partiel": any(c['etat']=='inconnu' for c in criteres), "eliminatoire": elimine,
            "criteres": criteres, "besoin": dict(besoin),
            "formule": "Somme des points acquis ; inconnus sans points ; interdiction éliminatoire selon config/score.yaml"}


def calculer(data: dict, config: Score, besoin: dict | None = None) -> dict:
    """Fonction pure : données de score_inputs → score cible et alternatives."""
    besoin = besoin or {}
    place, activite = data.get('place'), data.get('activity')
    if not place or not activite:
        return {"score": None, "alternatives": []}
    candidates = data.get('candidates') or []
    cible = next(((i, z) for i,z in enumerate(candidates)
                  if place.get('code_zone') and str(z.get('code_zone'))==str(place['code_zone'])), None)
    i, z = cible if cible else (None, place)
    chemin = f'candidates[{i}]' if cible else 'place'
    score = _score(z, chemin, place.get('industrial_ok'), config, besoin)
    score['cible'] = {"code_zone": place.get('code_zone'), "nom": place.get('name_fr') or place.get('name_ar'),
                      "note": place.get('note')}
    # Campagne du 28/11 : Mghira, 55/100 « favorable » sans aucun lot libre et sans autre zone. Une zone de l'AFI
    # sans lot libre appelle aussi la réorientation (vers des zones avec des lots, même moins bien notées).
    score['sans_lot_libre'] = bool(cible) and z.get('lots_available') == 0
    alternatives = []
    if score['valeur'] < config.seuil_reorientation or score['eliminatoire'] or score['sans_lot_libre']:
        vus = set()
        for i, z in enumerate(candidates):
            code = str(z.get('code_zone') or '')
            if not code or code in vus or code == str(place.get('code_zone')):
                continue
            vus.add(code)
            if not _nombre(z.get('lots_available')) or z['lots_available'] <= 0 or z.get('banned') is True:
                continue
            s = _score(z, f'candidates[{i}]', True, config, besoin)
            if s['valeur'] <= score['valeur'] and not score['sans_lot_libre']:
                continue
            alternatives.append({"code_zone":code, "score":s['valeur'], "detail":s,
                                 "regional_dev":z.get('regional_dev') is True,
                                 "raison":"Zone AFI avec lots libres ; compatibilité à confirmer",
                                 "distance_km":z.get('distance_km')})
        alternatives.sort(key=lambda a: (-a['score'], not a['regional_dev'],
                                         a['distance_km'] if _nombre(a['distance_km']) else math.inf, a['code_zone']))
        selection = alternatives[:config.nombre_alternatives]
        regionale = next((a for a in alternatives if a['regional_dev']), None)
        if selection and regionale and not any(a['regional_dev'] for a in selection):
            selection[-1] = regionale
        alternatives = selection
    return {"score":score, "alternatives":alternatives}
