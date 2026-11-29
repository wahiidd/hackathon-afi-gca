"""D-BNF3, D-LIV3 : l'outil de mesure de la reconnaissance vocale (outils/mesurer_voix.py), sans le service vocal.

La mesure réelle (Whisper et Piper locaux) est dans docs/mesures_voix.md ; ici, on vérifie que le taux d'erreur par
mot est juste : une vraie erreur compte, une autre écriture du même mot ne compte pas.
"""
import pytest

from outils.mesurer_voix import PHRASES, SEUIL_S, rapport, wer


@pytest.mark.parametrize("attendu, transcrit, taux", [
    ("Je cherche un terrain industriel à Sousse.", "je cherche un terrain industriel a sousse", 0.0),   # casse, accents
    ("Je cherche un terrain industriel à Sousse.", "Je cherche en terrain industriel à Sousse.", 1 / 7),
    ("I need three thousand square meters", "I need 3000 square metres", 0.0),    # nombre en chiffres, orthographe
    ("Plastik fabrikası için üç bin metrekare lazım.", "Plastik fabrikası için 3.000 metrekare lazım.", 0.0),
    ("كم سعر المتر المربع في المنستير؟", "كم سعر المتر المربع في المنستير", 0.0),
    ("أحتاج ثلاثة آلاف متر مربع", "أحتاج ٣٠٠٠ متر مربع", 0.0),                    # chiffres arabes orientaux
    ("Zeig mir die Zonen in einer Tabelle.", "Zeitmedizonen in eine Tabelle.", 5 / 7),
    ("Mets les zones dans un tableau.", "", 1.0),
])
def test_le_taux_d_erreur_par_mot_compte_les_vraies_erreurs_seulement(attendu, transcrit, taux):
    assert wer(attendu, transcrit) == pytest.approx(taux)


def test_le_rapport_donne_le_seuil_de_4_s_par_langue():
    lignes = [{"langue": lg, "phrase": p, "essai": 1, "transcription": p, "duree_audio_s": 2.0, "temps_s": 1.1, "wer": 0.0}
              for lg, ps in PHRASES.items() for p in ps]
    texte = rapport(lignes, "http://127.0.0.1:8830")
    assert SEUIL_S == 4.0 and set(PHRASES) == {"fr", "en", "ar", "de", "tr"}
    assert "| fr | 6 | 1.10 s | 1.10 s | 6/6 | 0.0 % | 6/6 |" in texte
    assert "voix de synthèse" in texte                                  # la limite est écrite dans le rapport
