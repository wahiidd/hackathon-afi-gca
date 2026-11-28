import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import agent
import app as api


def zone_test() -> dict:
    return {
        "id": 7,
        "nom_fr": "Zone test",
        "nom_ar": "منطقة الاختبار",
        "gouvernorat": "Tunis",
        "gouvernorat_ar": "تونس",
        "lat": 36.8,
        "lng": 10.1,
        "lots_dispo": 3,
        "lots_total": 10,
        "plus_grand_lot": 5000,
        "distances_km": {"port": 5},
        "taux_subvention": 65,
        "prix": 100,
        "prix_subventionne": 35,
        "source": "afi.sql · zones.code_zone=7",
    }


class AgentLanguageTests(unittest.TestCase):
    def test_chat_api_transmet_la_langue_choisie_a_l_agent(self):
        question = api.Question(message="Where are the industrial zones?", langue="en")
        with patch.object(api.agent, "repondre", return_value={"message": "Hello"}) as repondre:
            resultat = api.chat(question)

        self.assertEqual(resultat["message"], "Hello")
        repondre.assert_called_once_with(
            question.message,
            question.historique,
            langue="en",
        )

    def test_erreur_api_est_traduite_dans_la_langue_choisie(self):
        question = api.Question(message="مرحبا", langue="ar")
        with patch.object(api.agent, "repondre", side_effect=RuntimeError("détail interne")):
            resultat = api.chat(question)

        self.assertIn("مشكلة تقنية", resultat["message"])
        self.assertNotIn("détail interne", resultat["message"])

    def test_api_zones_expose_le_nom_arabe_du_gouvernorat(self):
        zone = zone_test()
        zone.update({
            "lots_total": 10,
            "prix": 100,
            "distances_km": {"port": 5},
        })
        with patch.object(api.donnees, "zones", return_value=(zone,)):
            resultat = api.liste_zones()

        self.assertEqual(resultat[0]["gouvernorat_ar"], "تونس")

    def test_messages_et_etapes_sont_rediges_dans_les_trois_langues(self):
        textes_attendus = {
            "fr": ("J'ai compris", "lots disponibles", "Les démarches"),
            "en": ("I understood", "available lots", "Steps to acquire"),
            "ar": ("فهمت", "مقسم متاح", "إجراءات"),
        }

        for langue, attendus in textes_attendus.items():
            with self.subTest(langue=langue):
                with patch.object(agent.donnees, "zones", return_value=(zone_test(),)), \
                        patch.object(agent.donnees, "lots_disponibles", return_value=[]):
                    resultat = agent.repondre(
                        "J'ai besoin de 3000 m² près d'un port avec des aides",
                        langue=langue,
                    )

                self.assertIn(attendus[0], resultat["message"])
                self.assertIn(attendus[1], resultat["etapes"][0]["texte"])
                self.assertIn(attendus[2], resultat["etapes"][-1]["choix"][0]["label"])
                self.assertIn("afi.sql", resultat["sources"][0])

    def test_accueil_et_suggestions_sont_traduits_et_langue_inconnue_replie_en_francais(self):
        attendus = {
            "fr": ("Bonjour", "petit lot"),
            "en": ("Hello", "small, affordable lot"),
            "ar": ("مرحباً", "مقسم صغير"),
        }

        for langue, (salutation, suggestion) in attendus.items():
            with self.subTest(langue=langue):
                resultat = agent.repondre("Bonjour", langue=langue)
                self.assertIn(salutation, resultat["message"])
                self.assertTrue(any(suggestion in item for item in resultat["suggestions"]))

        resultat_inconnu = agent.repondre("Bonjour", langue="xx")
        self.assertIn("Bonjour", resultat_inconnu["message"])


if __name__ == "__main__":
    unittest.main()
