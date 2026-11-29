"""Emplacement et choix des modèles vocaux locaux (repris de dev/afifa-2/backend/voix_config.py, travail d'Ahmed).

D-BNF10 : les moteurs se choisissent dans `voix.toml` (ou le fichier donné par VOIX_CONFIG), jamais dans le code.
Les modèles sont téléchargés une fois par `telecharger_modeles.py` dans voix/models/ (ignoré par Git).
"""
import os
import tomllib
from pathlib import Path, PurePosixPath

PROJECT_ROOT = Path(__file__).resolve().parent
VOICE_MODEL_ROOT = PROJECT_ROOT / "models" / "voice"
CONFIG = Path(os.environ.get("VOIX_CONFIG", PROJECT_ROOT / "voix.toml"))

with CONFIG.open("rb") as _f:
    _c = tomllib.load(_f)

WHISPER_ENGINE = _c["reconnaissance"]["moteur"]
WHISPER_REPOSITORY = _c["reconnaissance"]["depot"]
WHISPER_MODEL_PATH = VOICE_MODEL_ROOT / _c["reconnaissance"]["dossier"]
WHISPER_FILES = tuple(_c["reconnaissance"]["fichiers"])
WHISPER_THREADS = int(_c["reconnaissance"].get("fils", 4))

PIPER_ENGINE = _c["synthese"]["moteur"]
PIPER_REPOSITORY = _c["synthese"]["depot"]
PIPER_REVISION = _c["synthese"]["revision"]
PIPER_MODEL_ROOT = VOICE_MODEL_ROOT / "piper"
PIPER_VOICES = {langue: PurePosixPath(chemin) for langue, chemin in _c["synthese"]["voix"].items()}
