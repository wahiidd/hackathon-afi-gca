"""D-LIV2 (démonstration minutée, écrit et voix dans les 8 langues, arabizi compris) et D-LIV5 (note d'une page :
limites et travail restant). On vérifie que le scénario tient ce qu'il annonce, sans LLM."""
import re
from pathlib import Path

from afifa.graphe.langue import detecter

DOCS = Path(__file__).resolve().parents[2] / "docs"
LANGUES = {"fr", "en", "ar", "tn", "dz", "ly", "de", "tr"}


def _etapes():
    etapes = []
    for ligne in (DOCS / "demo.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in ligne.split("|")]
        if len(c) > 6 and re.fullmatch(r"\d+:\d\d", c[1]):
            etapes.append({"temps": c[1], "langue": c[2], "mode": c[3], "message": c[4]})
    return etapes


def test_la_demonstration_couvre_les_8_langues_l_arabizi_et_la_voix():
    etapes = _etapes()
    assert {e["langue"] for e in etapes} >= LANGUES
    assert {e["langue"] for e in etapes if e["mode"] == "voix"} >= {"fr", "ar"}
    assert sum(detecter(e["message"]).ecriture == "arabizi" for e in etapes if e["langue"] in LANGUES) >= 3


def test_chaque_message_de_la_demonstration_est_reconnu_dans_sa_langue():
    for e in (e for e in _etapes() if e["langue"] in LANGUES):
        assert detecter(e["message"]).code == e["langue"], e["message"]


def test_la_demonstration_tient_en_10_minutes_dans_l_ordre():
    minutes = [int(m) * 60 + int(s) for m, s in (e["temps"].split(":") for e in _etapes())]
    assert minutes == sorted(minutes) and minutes[-1] < 10 * 60


def test_la_note_des_limites_tient_sur_une_page_et_couvre_l_essentiel():
    note = (DOCS / "limites.md").read_text(encoding="utf-8")
    assert len(note.split()) <= 750                                     # une page
    for partie in ("Données", "Modèle", "Voix", "Apprentissage", "Sécurité", "Avant la production"):
        assert f"## {partie}" in note
