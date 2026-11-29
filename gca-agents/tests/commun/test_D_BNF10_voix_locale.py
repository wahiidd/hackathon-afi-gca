"""D-BNF10 : moteurs de voix interchangeables par configuration, et une seule vérité.

Le service vocal (`afi-data-platform/voix`) lit ses moteurs dans `voix/voix.toml` ; l'équipe les déclare dans
`config/moteurs.yaml` (licences, D-BNF12). Les deux doivent dire la même chose : mêmes voix Piper pour les mêmes
langues, même modèle de reconnaissance. Sauté si le service vocal n'est pas dans ce dépôt (branche sans voix/).
"""
import tomllib
from pathlib import Path, PurePosixPath

import pytest

from commun.config import charger_config

VOIX = Path(__file__).resolve().parents[3] / "afi-data-platform" / "voix" / "voix.toml"


@pytest.fixture
def voix():
    if not VOIX.exists():
        pytest.skip("service vocal absent de ce dépôt (afi-data-platform/voix/voix.toml)")
    return tomllib.loads(VOIX.read_text(encoding="utf-8"))


def test_memes_voix_pour_les_memes_langues(voix):
    equipe = charger_config(env={}).moteurs.synthese.voix
    service = {langue: PurePosixPath(chemin).stem for langue, chemin in voix["synthese"]["voix"].items()}
    assert service == dict(equipe)


def test_meme_modele_de_reconnaissance(voix):
    defaut = charger_config(env={}).moteurs.reconnaissance.defaut
    assert (voix["reconnaissance"]["moteur"], voix["reconnaissance"]["dossier"]) == (defaut.moteur, defaut.modele)
