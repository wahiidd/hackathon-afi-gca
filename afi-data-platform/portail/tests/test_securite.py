import sys
from pathlib import Path

from cryptography.fernet import Fernet

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import securite as sec  # noqa: E402


def test_mot_de_passe_hache_et_verifie():
    h = sec.hacher_mot_de_passe("Usine2026")
    assert "Usine2026" not in h and h.startswith("scrypt$")
    assert sec.verifier_mot_de_passe("Usine2026", h)
    assert not sec.verifier_mot_de_passe("usine2026", h)
    assert sec.hacher_mot_de_passe("Usine2026") != h          # sel différent à chaque fois


def test_regle_mot_de_passe():
    assert sec.mot_de_passe_valide("court1")
    assert sec.mot_de_passe_valide("sanschiffre")
    assert sec.mot_de_passe_valide("Usine2026") is None


def test_coffre_chiffre_et_empreinte_stable():
    c = sec.Coffre(Fernet.generate_key().decode())
    blob = c.chiffrer({"nom": "Ben Salah", "cin": "01234567"})
    assert b"Ben Salah" not in blob and b"01234567" not in blob
    assert c.dechiffrer(blob)["cin"] == "01234567"
    assert c.empreinte_email(" Walid@Example.tn ") == c.empreinte_email("walid@example.tn")
    assert "walid" not in c.empreinte_email("walid@example.tn")


def test_masquage():
    assert sec.masquer_email("walid@example.tn") == "w•••@example.tn"
    assert sec.initiales("walid", "ben salah") == "W. B."
    assert sec.masquer_telephone("+216 98 765 432") == "•• ••• •32"


def test_jeton_stocke_seulement_en_empreinte():
    jeton, empreinte = sec.nouveau_jeton()
    assert jeton != empreinte and sec.empreinte_jeton(jeton) == empreinte
