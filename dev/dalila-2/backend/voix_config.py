from pathlib import Path, PurePosixPath

PROJECT_ROOT = Path(__file__).resolve().parents[1]
VOICE_MODEL_ROOT = PROJECT_ROOT / "models" / "voice"

WHISPER_REPOSITORY = "Systran/faster-whisper-small"
WHISPER_MODEL_PATH = VOICE_MODEL_ROOT / "faster-whisper-small"

PIPER_REPOSITORY = "rhasspy/piper-voices"
PIPER_REVISION = "v1.0.0"
PIPER_MODEL_ROOT = VOICE_MODEL_ROOT / "piper"
PIPER_VOICES = {
    "fr": PurePosixPath("fr/fr_FR/siwis/medium/fr_FR-siwis-medium.onnx"),
    "en": PurePosixPath("en/en_US/ljspeech/medium/en_US-ljspeech-medium.onnx"),
    "ar": PurePosixPath("ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx"),
}
