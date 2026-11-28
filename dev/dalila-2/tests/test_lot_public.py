import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import donnees
import app as api
from fastapi import HTTPException


class LotPublicTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "afi.db"
        connection = sqlite3.connect(self.database)
        try:
            connection.executescript(
                """
                CREATE TABLE lots (
                    LOT_ID INTEGER, ZONE_ID INTEGER, LOT_NUM TEXT, LOT_SUP_LOTIS REAL,
                    LOT_NATURE INTEGER, LOT_ETAPE INTEGER, LOT_PROMOTEUR TEXT, LOT_CONTRAT TEXT
                );
                CREATE TABLE lots_kml (ZONE_ID INTEGER, LOT_NUM TEXT, LOT_COORDINATES TEXT);
                INSERT INTO lots VALUES (11, 42, 'A1', 1200, 1, 1, 'privé', 'confidentiel');
                INSERT INTO lots VALUES (12, 42, 'A2', 900, 1, 2, 'privé', 'confidentiel');
                INSERT INTO lots_kml VALUES (42, 'A1', '10.1,36.1,0 10.2,36.2,0');
                """
            )
        finally:
            connection.close()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_retourne_uniquement_les_champs_publics_du_lot_disponible(self):
        with patch.object(donnees, "BASE", self.database):
            lot = donnees.lot_par_id(11)

        self.assertEqual(lot["id"], 11)
        self.assertEqual(lot["zone_id"], 42)
        self.assertEqual(lot["contour"], [[36.1, 10.1], [36.2, 10.2]])
        self.assertNotIn("LOT_PROMOTEUR", lot)
        self.assertNotIn("LOT_CONTRAT", lot)

    def test_ne_retourne_pas_un_lot_indisponible_ou_inconnu(self):
        with patch.object(donnees, "BASE", self.database):
            self.assertIsNone(donnees.lot_par_id(12))
            self.assertIsNone(donnees.lot_par_id(999))

    def test_api_expose_un_lot_public_et_repond_404_sinon(self):
        lot = {"id": 11, "zone_id": 42, "numero": "A1", "surface": 1200, "contour": []}
        with patch.object(api.donnees, "lot_par_id", return_value=lot):
            self.assertEqual(api.lot_public(11), lot)

        with patch.object(api.donnees, "lot_par_id", return_value=None):
            with self.assertRaises(HTTPException) as erreur:
                api.lot_public(999)
        self.assertEqual(erreur.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()
