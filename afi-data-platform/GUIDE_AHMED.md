# Guide Ahmed — carte améliorée + 3D (branche `feat/carte-3d`)

Ton rôle : tu es **le seul à modifier la carte**. Walid fait la bulle Afifa (`features/afifa/*`) et pilote la carte
uniquement via `MapActionsService`, que tu fournis.

> Le code ci-dessous est un point de départ, pas encore testé. Lis `AGENTS.md` (sections 5 et 7) avant de commencer.

---

## Étape 0 — Installer le projet (environ 30 min)

1. `git clone` du dépôt, puis `copy .env.example .env`.
2. Dans `.env` : `AFI_SOURCE_DIR=` le chemin complet du dossier de données AFI (celui qui contient `Chatbot Dalila/`).
3. **Python 3.11** (pas 3.14 : `onnxruntime` n'existe pas pour 3.14) :

```powershell
py -3.11 -m venv .venv
.venv\Scripts\pip install --timeout 120 --retries 20 -r requirements.txt
docker compose up -d db
.venv\Scripts\python -m pipelines.cli doctor
.venv\Scripts\python -m pipelines.cli migrate
.venv\Scripts\python -m pipelines.cli run-static
docker compose up -d --build scheduler
```

4. Ta branche :

```powershell
git switch carte-afi
git switch -c feat/carte-3d
```

5. La carte : `cd frontend`, `npm ci`, `npm start` → http://localhost:4200 (clé MapTiler gratuite dans « Configurer la carte »).

---

## Étape 1 — Route d'API des contours de lots (Python)

Les contours sont dans `territory.lot_shapes` (5 354 lots, 86 zones) mais aucun outil ne les renvoie.

Dans `pipelines/core/tools.py`, avant `TOOLS = …` :

```python
def zone_lots_geojson(code_zone):
    """Plot outlines of one zone as GeoJSON for the map: number, area, availability. Never the owner."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute("""SELECT s.lot_num, COALESCE(l.area_lotted_m2, s.area_m2) AS area_m2,
                              COALESCE(l.available, false) AS available, l.project_sector,
                              ST_AsGeoJSON(s.geom, 7)::json AS geometry
                       FROM territory.lot_shapes s
                       LEFT JOIN territory.public_lots l USING (code_zone, lot_num)
                       WHERE s.code_zone = %s""", (str(code_zone),))
        rows = cur.fetchall()
        features = [{"type": "Feature", "geometry": r.pop("geometry"), "properties": r} for r in rows]
        return _out(cur, "zone_lots_geojson", {"type": "FeatureCollection", "features": features},
                    ["afi_dump"], [AVAILABLE_NOTE, None if rows else "no plot outlines for this zone"])
```

- Ajouter `zone_lots_geojson` dans le tuple `TOOLS` et dans `AGENT_TOOLS["afifa"]`.
- Test dans `tests/test_datapool.py` (le propriétaire ne doit jamais sortir) :

```python
def test_zone_lots_geojson_hides_owners():
    d = _sourced(T.zone_lots_geojson("932119"))
    assert d["type"] == "FeatureCollection" and d["features"]
    assert set(d["features"][0]["properties"]) == {"lot_num", "area_m2", "available", "project_sector"}
```

- Redémarrer l'API : `docker restart afi-datapool-scheduler`
- Vérifier : http://127.0.0.1:8800/tools/zone_lots_geojson?code_zone=932119
- Erreur de permission ? Ajouter un `GRANT SELECT ON territory.lot_shapes …` dans une **nouvelle** migration
  `db/migrations/013_….sql` (ne jamais modifier une migration existante), puis `cli migrate`.

---

## Étape 2 — `MapActionsService` (le contrat avec la bulle de Walid)

**À pousser en premier, même vide**, pour que Walid avance sans t'attendre.
Fichier : `frontend/src/app/core/services/map-actions.service.ts`

```ts
import { Injectable } from '@angular/core';
import * as maplibregl from 'maplibre-gl';

@Injectable({ providedIn: 'root' })
export class MapActionsService {
  private map?: maplibregl.Map;
  attach(map: maplibregl.Map): void { this.map = map; }   // appelé par MapView au 'load'

  flyToZone(code: string): Promise<void> { return Promise.resolve(); }      // flyTo + pitch
  highlightZone(code: string): void {}                                     // contour de la zone
  highlightLot(code: string, lotNum: string): void {}                      // couleur du lot
  addNote(lngLat: [number, number], text: string): void {}                 // maplibregl.Popup
  show3DProject(code: string, lotNum: string): Promise<void> { return Promise.resolve(); } // volume 3D
  clear(): void {}                                                         // enlève tout
}
```

Dans `features/map-view/map-view.ts`, dans `map.on('load', …)` : `this.actions.attach(map);`
(avec `private readonly actions = inject(MapActionsService);`).

Ne change pas les signatures sans prévenir Walid.

---

## Étape 3 — Brancher la carte sur l'API

- `core/services/data-platform.service.ts` : ajouter
  - `searchZones(params)` → `GET /api/tools/search_zones` (renvoie `lat`, `lon`, `regional_dev`, `price_m2`, `lots_available`…)
  - `zoneLots(code)` → `GET /api/tools/zone_lots_geojson?code_zone=…`
- `map-view.ts` : `markerData` construit à partir de `search_zones` au lieu de l'inventaire JSON local.
- Recherche et filtres → `search_zones`. Réactiver « Avantages financiers » via `regional_dev`.
- Ignorer les zones avec `location_ok = false` (coordonnées fausses dans les données AFI).

---

## Étape 4 — La 3D (de la plus simple à la plus forte)

**a) Vol de caméra** (pour `flyToZone`) :

```ts
this.map.flyTo({ center: [lon, lat], zoom: 16, pitch: 60, bearing: -20, duration: 3000 });
```

**b) Lots en relief** (en entrant dans une zone) :

```ts
map.addSource('lots', { type: 'geojson', data: geojson });
map.addLayer({
  id: 'lots-3d', type: 'fill-extrusion', source: 'lots',
  paint: {
    'fill-extrusion-color': ['case', ['get', 'available'], '#2f9e6b', '#b0b7bf'],
    'fill-extrusion-height': ['case', ['get', 'available'], 4, 1.5],
    'fill-extrusion-opacity': 0.85,
  },
});
```

**c) Relief du terrain** (même clé MapTiler) :

```ts
map.addSource('terrain', { type: 'raster-dem',
  url: `https://api.maptiler.com/tiles/terrain-rgb-v2/tiles.json?key=${key}` });
map.setTerrain({ source: 'terrain', exaggeration: 1.3 });
```

**d) Volume du projet sur le lot** (`show3DProject`) — la démo la plus forte :

Les règles sont dans `zone_details().rules` (`kind = zone_urbanism`, champ `params`).
Exemple Ras El Marj (932119) : `"cos": "0.50"`, `"height": "12–15 m (R+3)"`.

1. `npm i @turf/transform-scale`
2. Réduire le contour du lot d'un facteur `Math.sqrt(cos)` (0,71 pour COS 0,5) → emprise = COS × surface du lot.
3. Hauteur = le plus grand nombre avant « m » (15 dans « 12–15 m »).
4. Couche `fill-extrusion` de cette hauteur, couleur AFI, semi-transparente.
5. Afficher sous le volume : « Volume indicatif — règles issues de l'OCR, non vérifiées ».
   Seules les 10 zones de démo ont été vérifiées à la main (délais et interdictions), **pas** le COS ni la hauteur.

Pas faisable : les bâtiments réels déjà construits sur les lots (aucune donnée). Modèle d'usine glTF (three.js) = bonus seulement.

---

## Étape 5 — Améliorer la carte

- Zones colorées selon la subvention (Zone 1 : 65 %, Zone 2 : 85 %).
- Lots visibles à partir du zoom 13.
- Calques à cocher : port, gare, autoroute, services proches (données de `zone_details`).
- Légende claire.
- Affichage mobile, et arabe de droite à gauche.

---

## Règles d'équipe

| Fichier | Qui |
| --- | --- |
| `features/map-view/*`, `map-actions.service.ts`, `pipelines/core/tools.py` | Ahmed |
| `features/afifa/*` | Walid |
| `core/i18n/dictionary.ts` | Les deux : clés `map.*` pour Ahmed, `afifa.*` pour Walid |
| `styles.css` | Couleurs de la charte AFI seulement, définies ensemble ; le reste dans les composants |

- Avant chaque push : `.venv\Scripts\python -m pytest -q tests` doit rester vert.
- Fusion avec Walid deux fois par jour.

## Ordre

1. `MapActionsService` vide → push tout de suite.
2. Route d'API des lots + test.
3. Carte branchée sur l'API.
4. Vol de caméra + lots en 3D → **1re fusion avec Walid**.
5. Relief, puis volume du projet.
6. Améliorations de la carte.

Démo visée : « Je veux 3 000 m² à Sfax » → Afifa vole vers Menzel Chekir → surligne le lot 15 → volume 3D sur le lot.
