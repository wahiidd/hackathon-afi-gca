import asyncio
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as api
import voix
from fastapi import HTTPException


class FausseRequeteAudio:
    def __init__(self, morceaux: list[bytes], content_type: str = "audio/webm"):
        self.headers = {"content-type": content_type}
        self.morceaux = morceaux

    async def stream(self):
        for morceau in self.morceaux:
            yield morceau


class FauxModeleWhisper:
    def __init__(self):
        self.chemin_audio = None

    def transcribe(self, chemin: str, language: str, vad_filter: bool, **_options):
        self.chemin_audio = Path(chemin)
        self.assertions = (language, vad_filter, self.chemin_audio.read_bytes())
        return iter([SimpleNamespace(text=" recognized words ")]), None


class FausseVoixPiper:
    def synthesize_wav(self, texte: str, fichier_wav):
        fichier_wav.setnchannels(1)
        fichier_wav.setsampwidth(2)
        fichier_wav.setframerate(22050)
        fichier_wav.writeframes(b"\x00\x00")


class VoiceTests(unittest.TestCase):
    def test_un_modele_whisper_sans_vocabulaire_n_est_pas_pret(self):
        with tempfile.TemporaryDirectory() as temporaire:
            racine = Path(temporaire)
            whisper = racine / "whisper"
            whisper.mkdir()
            for nom in ("model.bin", "config.json", "tokenizer.json"):
                (whisper / nom).touch()

            piper = racine / "piper"
            voix_locale = piper.joinpath(*voix.PIPER_VOICES["fr"].parts)
            voix_locale.parent.mkdir(parents=True)
            voix_locale.touch()
            Path(f"{voix_locale}.json").touch()

            with (
                patch.object(voix, "WHISPER_MODEL_PATH", whisper),
                patch.object(voix, "PIPER_MODEL_ROOT", piper),
            ):
                disponibilite = voix.disponibilite("fr")
                self.assertFalse(disponibilite["recognition"])
                self.assertFalse(disponibilite["ready"])

                (whisper / "vocabulary.txt").touch()
                disponibilite = voix.disponibilite("fr")
                self.assertTrue(disponibilite["recognition"])
                self.assertTrue(disponibilite["ready"])

    def test_la_transcription_utilise_le_modele_local_et_supprime_le_fichier_temporaire(self):
        modele = FauxModeleWhisper()
        with patch.object(voix, "_charger_whisper", return_value=modele):
            texte = voix.transcrire(b"audio local", "en", "audio/webm;codecs=opus")

        self.assertEqual(texte, "recognized words")
        self.assertEqual(modele.assertions, ("en", True, b"audio local"))
        self.assertIsNotNone(modele.chemin_audio)
        self.assertFalse(modele.chemin_audio.exists())

    def test_la_synthese_piper_produit_un_wav_en_memoire(self):
        with patch.object(voix, "_charger_piper", return_value=FausseVoixPiper()):
            audio = voix.synthetiser("Hello Afifa", "en")

        self.assertTrue(audio.startswith(b"RIFF"))
        self.assertIn(b"WAVE", audio[:12])

    def test_l_api_transmet_le_fichier_audio_et_la_langue_au_moteur_local(self):
        requete = FausseRequeteAudio([b"clip", b" audio"])
        with patch.object(api.voix, "transcrire", return_value="question reconnue") as transcrire:
            resultat = asyncio.run(api.transcrire_voix(requete, langue="ar"))

        self.assertEqual(resultat, {"text": "question reconnue"})
        transcrire.assert_called_once_with(b"clip audio", "ar", "audio/webm")

    def test_l_api_refuse_les_enregistrements_trop_volumineux(self):
        requete = FausseRequeteAudio([b"1234"])
        with patch.object(api, "MAX_AUDIO_BYTES", 3):
            with self.assertRaises(HTTPException) as erreur:
                asyncio.run(api.transcrire_voix(requete, langue="fr"))

        self.assertEqual(erreur.exception.status_code, 413)

    def test_l_api_refuse_un_format_audio_non_pris_en_charge(self):
        requete = FausseRequeteAudio([b"audio"], content_type="application/octet-stream")
        with self.assertRaises(HTTPException) as erreur:
            asyncio.run(api.transcrire_voix(requete, langue="fr"))

        self.assertEqual(erreur.exception.status_code, 415)

    def test_la_synthese_renvoie_un_fichier_wav_local(self):
        requete = api.SpeechRequest(text="Bonjour Afifa", langue="fr")
        with patch.object(api.voix, "synthetiser", return_value=b"wav local") as synthetiser:
            resultat = api.synthese_vocale(requete)

        self.assertEqual(resultat.body, b"wav local")
        self.assertEqual(resultat.media_type, "audio/wav")
        synthetiser.assert_called_once_with("Bonjour Afifa", "fr")


if __name__ == "__main__":
    unittest.main()


class HallucinationsTest(unittest.TestCase):
    """Essai du 29/11 : un bip (aucune parole) était transcrit « Sous-titres réalisés par la communauté d'Amara.org »."""

    def test_phrases_de_sous_titres_ecartees(self):
        self.assertTrue(voix._hallucination("Sous-titres réalisés par la communauté d'Amara.org"))
        self.assertTrue(voix._hallucination("Thanks for watching!"))
        self.assertFalse(voix._hallucination("Je cherche un terrain industriel à Sousse"))

    def test_passage_sans_parole_ecarte(self):
        modele = SimpleNamespace(transcribe=lambda *_a, **_k: (iter([
            SimpleNamespace(text=" Sous-titres réalisés par la communauté d'Amara.org ", no_speech_prob=0.2),
            SimpleNamespace(text=" bruit ", no_speech_prob=0.9),
            SimpleNamespace(text=" Je cherche un terrain à Sfax ", no_speech_prob=0.05)]), None))
        with patch.object(voix, "_charger_whisper", return_value=modele):
            self.assertEqual(voix.transcrire(b"RIFF", "fr", "audio/wav"), "Je cherche un terrain à Sfax")
