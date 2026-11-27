"""D-BF3 (contrôle) : la réponse est dans la langue ET l'écriture du visiteur ; question en arabizi, réponse en arabizi.

Le vérificateur contrôle l'écriture ; le choix de la langue reviendra au module langue (B10).
"""
import pytest

from commun.contrats import ReponseAgent
from commun.verificateur import ecriture_conforme, verifier


@pytest.mark.parametrize("texte, ecriture, conforme", [
    ("المنطقة الصناعية بني خلاد قريبة من الميناء.", "arabe", True),
    ("La zone de Béni Khalled est proche du port.", "arabe", False),
    ("Famma zone 9rib mel port, n7ebb n3awnek.", "arabizi", True),
    ("La zone de Béni Khalled est proche du port.", "arabizi", False),       # du français, pas de l'arabizi
    ("المنطقة قريبة من الميناء.", "arabizi", False),
    ("The zone is close to the port.", "latine", True),
    ("المنطقة قريبة من الميناء.", "latine", False),
])
def test_ecriture(texte, ecriture, conforme):
    assert ecriture_conforme(texte, ecriture) is conforme


def test_le_verificateur_rejette_une_mauvaise_ecriture():
    reponse = ReponseAgent(texte="La zone est proche du port.", source="llm")
    v = verifier(reponse, enveloppes=[], message_visiteur="n7eb terrain f Sfax", langue="tn", ecriture="arabizi")
    assert not v.ok and not v.ecriture_ok


def test_les_balises_et_noms_de_zones_ne_faussent_pas_l_ecriture():
    texte = "المنطقة الصناعية [[ZONE:931208:Beni khalled Borj Ettoumi]] قريبة من الميناء وفيها مقاسم متاحة."
    assert ecriture_conforme(texte, "arabe")
