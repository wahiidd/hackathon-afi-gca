"""Seed territory tables (zones, lots, amenities, places) from Angular inventaire_afi_partiel.json and zone-markers.json"""
import json
from pathlib import Path
from pipelines.core.db import connect

def seed():
    angular_dir = Path(__file__).resolve().parents[2] / "public"
    if not (angular_dir / "inventaire_afi_partiel.json").exists():
        angular_dir = Path(r"C:\3 eme BI\hackathon\carte-afi-angular\public")
    inv_file = angular_dir / "inventaire_afi_partiel.json"
    markers_file = angular_dir / "zone-markers.json"

    if not inv_file.exists() or not markers_file.exists():
        print("Files not found")
        return

    with open(inv_file, encoding="utf-8") as f:
        inv_data = json.load(f)
    with open(markers_file, encoding="utf-8") as f:
        markers_data = json.load(f)

    markers_by_id = {m["id"]: m for m in markers_data.get("zones", [])}

    with connect() as conn, conn.cursor() as cur:
        # 1. Update governorates in territory.places with afi_gouv_id
        gouv_map = {}
        for g_idx, g_obj in enumerate(inv_data.get("carte_actuelle", {}).get("gouvernorats", []), start=1):
            g_name = g_obj["nom"]
            gouv_map[g_name] = g_idx
            cur.execute("""
                UPDATE territory.places
                SET afi_gouv_id = %s
                WHERE kind = 'governorate' AND (name_fr = %s OR name_ar = %s)
            """, (g_idx, g_name, g_name))

        # 2. Insert or update zones
        lot_id_seq = 1000
        amenity_id_seq = 1000
        service_id_seq = 1000
        total_zones = 0
        total_lots = 0
        total_amenities = 0
        total_services = 0

        for g_obj in inv_data.get("carte_actuelle", {}).get("gouvernorats", []):
            g_name = g_obj["nom"]
            gid = gouv_map.get(g_name, 1)

            for z_obj in g_obj.get("zones", []):
                code = str(z_obj["code"])
                name = z_obj["nom"]
                marker = markers_by_id.get(code, {})
                coords = marker.get("coordinates", [10.0, 36.0])
                lon, lat = coords[0], coords[1]
                fin_zone = marker.get("financialZone", 0)
                reg_dev = (fin_zone > 0)
                price = marker.get("price", 100)

                # Upsert into territory.zones
                cur.execute("""
                    INSERT INTO territory.zones (
                        code_zone, name_fr, name_ar, gouv_id, area_total_m2, area_developed_m2,
                        regional_dev, price_m2, shown_on_map, location, source_id
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        ST_SetSRID(ST_MakePoint(%s, %s), 4326), 'seed_inventory'
                    ) ON CONFLICT (code_zone) DO UPDATE SET
                        name_fr = EXCLUDED.name_fr,
                        name_ar = EXCLUDED.name_ar,
                        gouv_id = EXCLUDED.gouv_id,
                        regional_dev = EXCLUDED.regional_dev,
                        price_m2 = EXCLUDED.price_m2,
                        shown_on_map = EXCLUDED.shown_on_map,
                        location = EXCLUDED.location
                """, (code, name, name, gid, 100000, 80000, reg_dev, price, True, lon, lat))
                total_zones += 1

                # Amenities
                cur.execute("DELETE FROM territory.amenities WHERE code_zone = %s", (code,))
                for a in (z_obj.get("commodites") or []):
                    amenity_id_seq += 1
                    nom = a.get("nom", "")
                    val = a.get("valeur", "")
                    unit = a.get("unite", "")
                    val_str = f"{val} {unit}".strip() if val else (unit or "actif")
                    cur.execute("""
                        INSERT INTO territory.amenities (id, code_zone, label_fr, label_ar, value_text, source_id)
                        VALUES (%s, %s, %s, %s, %s, 'seed_inventory')
                    """, (amenity_id_seq, code, nom, nom, val_str))
                    total_amenities += 1

                # Proximity / Services
                cur.execute("DELETE FROM territory.services WHERE code_zone = %s", (code,))
                for p in (z_obj.get("proximite") or []):
                    service_id_seq += 1
                    p_type = str(p.get("type", "")).strip()
                    p_dist = p.get("distance")
                    p_lieu = p.get("lieu", "")
                    cur.execute("""
                        INSERT INTO territory.services (id, code_zone, category, name, distance_km, origin, source_id)
                        VALUES (%s, %s, %s, %s, %s, 'inventory', 'seed_inventory')
                    """, (service_id_seq, code, p_type, p_lieu, p_dist))
                    total_services += 1

                # Lots
                cur.execute("DELETE FROM territory.lots WHERE code_zone = %s", (code,))
                lots_raw = z_obj.get("lots", [])
                if isinstance(lots_raw, dict):
                    lots_list = lots_raw.get("lots_actuels_disponibles", []) or lots_raw.get("lots_historiques", [])
                else:
                    lots_list = lots_raw or []

                for l_idx, l in enumerate(lots_list, start=1):
                    lot_id_seq += 1
                    num = str(l.get("numero", l_idx))
                    area = l.get("superficie", {}).get("valeur", 2500) if isinstance(l.get("superficie"), dict) else 2500
                    sector = l.get("details_fiche", "Industrie diverse")

                    cur.execute("""
                        INSERT INTO territory.lots (
                            lot_id, code_zone, lot_num, area_lotted_m2, nature, stage, project_sector, source_id
                        ) VALUES (
                            %s, %s, %s, %s, 1, 1, %s, 'seed_inventory'
                        )
                    """, (lot_id_seq, code, num, area, sector))
                    total_lots += 1

        # 3. Log pipeline run so freshness reflects success
        cur.execute("""
            INSERT INTO meta.pipeline_runs (source_id, started_at, finished_at, data_as_of, status, rows_seen, rows_changed)
            VALUES ('afi_dump', now(), now(), now(), 'success', %s, %s)
        """, (total_zones, total_zones))

        conn.commit()
        print(f"Successfully seeded: {total_zones} zones, {total_lots} lots, {total_amenities} amenities, {total_services} services")

if __name__ == "__main__":
    seed()
