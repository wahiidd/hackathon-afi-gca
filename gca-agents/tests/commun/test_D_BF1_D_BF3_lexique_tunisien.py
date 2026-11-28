"""B10-tn : le lexique tunisien (commun/langue/tunisien.yaml) et la détection du tunisien (D-BF1, D-BF3).

Études du 27-28/11 : « نحب أرض في نابل » était lu comme de l'arabe standard, et les réponses aux questions en
tunisien étaient en français, en arabe standard ou en charabia (3 sur 9 dans la langue du visiteur).
"""
import re

import pytest

from afifa.graphe.langue import detecter
from commun.langue.tunisien import lexique, textes


@pytest.mark.parametrize("message, ecriture", [
    ("نحب أرض في نابل", "arabe"), ("قداش سوم المتر؟", "arabe"), ("عسلامة", "arabe"), ("يعيشك", "arabe"),
    ("نحب نعمل معمل في نابل، فما أرض؟", "arabe"), ("n7eb 9at3a f Bizerte", "arabizi"), ("aslema", "arabizi"),
    ("y3aychek", "arabizi"), ("behi merci barcha", "arabizi"), ("w soum el metre?", "arabizi"),
])
def test_le_tunisien_est_reconnu_dans_les_deux_ecritures(message, ecriture):
    lue = detecter(message)
    assert (lue.code, lue.ecriture) == ("tn", ecriture)


@pytest.mark.parametrize("message, code", [("أبحث عن أرض صناعية في بنزرت", "ar"), ("ما هو سعر الذهب اليوم؟", "ar"),
                                           ("كم دينار يساوي 1000 يورو؟", "ar"), ("Je cherche un terrain", "fr"),
                                           ("Hi", "en"), ("Thanks", "en")])
def test_l_arabe_standard_le_francais_et_l_anglais_restent_lus_comme_tels(message, code):
    assert detecter(message).code == code


def test_une_relance_sans_marqueur_garde_la_langue_de_la_conversation():
    historique = [{"role": "user", "content": "نحب أرض في نابل"}, {"role": "assistant", "content": "…"}]
    assert detecter("وفي بنزرت؟", historique=historique).code == "tn"
    assert detecter("وفي بنزرت؟").code == "ar"


def test_chaque_mot_cle_du_lexique_est_atteste_dans_le_corpus():
    """Un mot sans occurrence dans le corpus doit avoir une forme en lettres arabes attestée (« via »)."""
    preuves = lexique()["preuves"]
    for mot, (compte, via) in preuves.items():
        assert compte >= 5 or (via and preuves.get(via, [0])[0] >= 5), mot
    for mot in ("برشا", "باش", "متاع", "قداش", "barcha", "bech", "mta3", "9adech"):
        assert mot in preuves


@pytest.mark.parametrize("ecriture", ["arabe", "arabizi"])
def test_les_textes_ont_les_memes_cles_que_le_francais_et_les_memes_etiquettes(ecriture):
    from afifa.graphe.sans_ia import TEXTES
    t = textes(ecriture)
    assert set(TEXTES["fr"]) <= set(t)
    for cle, texte in TEXTES["fr"].items():
        assert set(re.findall(r"\{\w+\}", texte)) == set(re.findall(r"\{\w+\}", t[cle])), (ecriture, cle)
