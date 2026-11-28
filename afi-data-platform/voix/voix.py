"""Reconnaissance et synthèse vocales exécutées uniquement sur cette machine."""
from __future__ import annotations

import io
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

from voix_config import (
    PIPER_MODEL_ROOT,
    PIPER_REPOSITORY,
    PIPER_REVISION,
    PIPER_VOICES,
    WHISPER_MODEL_PATH,
)

LANGUES = {"fr", "en", "ar"}
# Vocabulaire du domaine donné à Whisper : il reconnaît mieux les noms de zones et de gouvernorats.
INVITES = {
    "fr": "Zone industrielle, lot, terrain, AFI, Sfax, Sousse, Monastir, Nabeul, Bizerte, Gabès, Kairouan, Ben Arous, Ariana, Zaghouan, Béja, Médenine, prix au mètre carré.",
    "en": "Industrial zone, plot, land, AFI, Sfax, Sousse, Monastir, Nabeul, Bizerte, Gabes, Kairouan, Ben Arous, Ariana, price per square metre.",
    "ar": "منطقة صناعية، مقسم، أرض، الوكالة العقارية الصناعية، صفاقس، سوسة، المنستير، نابل، بنزرت، قابس، القيروان، بن عروس، أريانة.",
}
_TYPES_AUDIO = {
    "audio/mp4": ".mp4",
    "audio/ogg": ".ogg",
    "audio/wav": ".wav",
    "audio/webm": ".webm",
}


class ModeleVocalIndisponible(RuntimeError):
    """Un moteur ou un modèle vocal local n'est pas installé."""


def _verifier_langue(langue: str) -> str:
    if langue not in LANGUES:
        raise ValueError(f"Langue vocale non prise en charge : {langue}")
    return langue


def _chemin_voix(langue: str) -> Path:
    return PIPER_MODEL_ROOT.joinpath(*PIPER_VOICES[_verifier_langue(langue)].parts)


def disponibilite(langue: str) -> dict[str, bool]:
    modele_piper = _chemin_voix(langue)
    reconnaissance = (
        (WHISPER_MODEL_PATH / "model.bin").is_file()
        and (WHISPER_MODEL_PATH / "config.json").is_file()
        and (WHISPER_MODEL_PATH / "tokenizer.json").is_file()
        and (WHISPER_MODEL_PATH / "vocabulary.txt").is_file()
    )
    synthese = modele_piper.is_file() and Path(f"{modele_piper}.json").is_file()
    return {
        "recognition": reconnaissance,
        "speech": synthese,
        "ready": reconnaissance and synthese,
    }


@lru_cache(maxsize=1)
def _charger_whisper():
    if not disponibilite("fr")["recognition"]:
        raise ModeleVocalIndisponible(
            "Modèle Whisper local absent. Lancez le script de téléchargement des modèles vocaux."
        )
    try:
        from faster_whisper import WhisperModel
    except ImportError as erreur:
        raise ModeleVocalIndisponible(
            "Le moteur faster-whisper est absent. Lancez `uv sync` dans dev/afifa-2."
        ) from erreur
    return WhisperModel(str(WHISPER_MODEL_PATH), device="cpu", compute_type="int8")


@lru_cache(maxsize=3)
def _charger_piper(langue: str):
    chemin = _chemin_voix(langue)
    if not chemin.is_file() or not Path(f"{chemin}.json").is_file():
        raise ModeleVocalIndisponible(
            f"Voix Piper locale absente pour {langue}. Lancez le script de téléchargement des modèles vocaux."
        )
    try:
        from piper import PiperVoice
    except ImportError as erreur:
        raise ModeleVocalIndisponible(
            "Le moteur Piper est absent. Lancez `uv sync` dans dev/afifa-2."
        ) from erreur
    return PiperVoice.load(str(chemin))


def transcrire(audio: bytes, langue: str, content_type: str) -> str:
    langue = _verifier_langue(langue)
    if not audio:
        return ""
    media_type = content_type.split(";", 1)[0].strip().lower()
    suffixe = _TYPES_AUDIO.get(media_type)
    if suffixe is None:
        raise ValueError(f"Format audio non pris en charge : {media_type}")

    modele = _charger_whisper()
    with tempfile.TemporaryDirectory(prefix="afifa-voice-") as dossier_temporaire:
        chemin_audio = Path(dossier_temporaire) / f"question{suffixe}"
        chemin_audio.write_bytes(audio)
        segments, _ = modele.transcribe(
            str(chemin_audio),
            language=langue,
            vad_filter=True,
            initial_prompt=INVITES.get(langue),
        )
        return " ".join(segment.text.strip() for segment in segments).strip()


def synthetiser(texte: str, langue: str) -> bytes:
    voix_locale = _charger_piper(_verifier_langue(langue))
    sortie = io.BytesIO()
    with wave.open(sortie, "wb") as fichier_wav:
        voix_locale.synthesize_wav(texte, fichier_wav)
    return sortie.getvalue()
