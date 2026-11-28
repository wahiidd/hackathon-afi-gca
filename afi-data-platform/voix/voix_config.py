"""Emplacement des modèles vocaux locaux (repris de dev/afifa-2/backend/voix_config.py, travail d'Ahmed).

Les modèles sont téléchargés une fois par `telecharger_modeles.py` dans voix/models/ (ignoré par Git).
"""
from pathlib import Path, PurePosixPath

PROJECT_ROOT = Path(__file__).resolve().parent
VOICE_MODEL_ROOT = PROJECT_ROOT / "models" / "voice"

WHISPER_REPOSITORY = "Systran/faster-whisper-small"
WHISPER_MODEL_PATH = VOICE_MODEL_ROOT / "faster-whisper-small"
WHISPER_FILES = ("model.bin", "config.json", "tokenizer.json", "vocabulary.txt")

PIPER_REPOSITORY = "rhasspy/piper-voices"
PIPER_REVISION = "v1.0.0"
PIPER_MODEL_ROOT = VOICE_MODEL_ROOT / "piper"
PIPER_VOICES = {
    "fr": PurePosixPath("fr/fr_FR/siwis/medium/fr_FR-siwis-medium.onnx"),
    "en": PurePosixPath("en/en_US/ljspeech/medium/en_US-ljspeech-medium.onnx"),
    "ar": PurePosixPath("ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx"),
}
