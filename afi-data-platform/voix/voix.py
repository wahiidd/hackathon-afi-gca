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
    WHISPER_THREADS,
)

LANGUES = set(PIPER_VOICES)                     # D-BNF10 : les langues des voix de voix.toml
# Vocabulaire du domaine donné à Whisper : il reconnaît mieux les noms de zones et de gouvernorats.
INVITES = {
    "fr": "Zone industrielle, lot, terrain, AFI, Sfax, Sousse, Monastir, Nabeul, Bizerte, Gabès, Kairouan, Ben Arous, Ariana, Zaghouan, Béja, Médenine, prix au mètre carré.",
    "en": "Industrial zone, plot, land, AFI, Sfax, Sousse, Monastir, Nabeul, Bizerte, Gabes, Kairouan, Ben Arous, Ariana, price per square metre.",
    "ar": "منطقة صناعية، مقسم، أرض، الوكالة العقارية الصناعية، صفاقس، سوسة، المنستير، نابل، بنزرت، قابس، القيروان، بن عروس، أريانة.",
    "de": "Industriezone, Grundstück, AFI, Sfax, Sousse, Monastir, Nabeul, Bizerte, Gabès, Kairouan, Preis pro Quadratmeter.",
    "tr": "Sanayi bölgesi, arsa, AFI, Sfax, Sousse, Monastir, Nabeul, Bizerte, Gabès, Kairouan, metrekare fiyatı.",
}
# Whisper partage la machine avec Ollama (le LLM d'Afifa) : quelques cœurs suffisent pour une phrase de 5 à 10 s.
CPU_THREADS = WHISPER_THREADS                  # voix.toml, [reconnaissance] fils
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
    return WhisperModel(str(WHISPER_MODEL_PATH), device="cpu", compute_type="int8", cpu_threads=CPU_THREADS)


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
        options = {"language": langue, "vad_filter": True, "initial_prompt": INVITES.get(langue)}
        try:
            segments, _ = modele.transcribe(str(chemin_audio), **options)
        except TypeError as erreur:
            # PyAV 15 et plus n'accepte plus `metadata_errors`, que faster-whisper 1.2 lui passe : on décode nous-mêmes.
            if "metadata_errors" not in str(erreur):
                raise
            segments, _ = modele.transcribe(_decoder(chemin_audio), **options)
        # Whisper invente des phrases de sous-titres sur du bruit ou du silence (essai du 29/11 : un bip donnait
        # « Sous-titres réalisés par la communauté d'Amara.org ») : on écarte les passages sans parole et ces phrases.
        gardes = [s.text.strip() for s in segments if getattr(s, "no_speech_prob", 0.0) < 0.6]
        texte = " ".join(g for g in gardes if g and not _hallucination(g)).strip()
        return texte


HALLUCINATIONS = ("amara.org", "sous-titres réalisés", "sous-titrage", "merci d'avoir regardé", "thanks for watching",
                  "thank you for watching", "subtitles by", "untertitel", "abonnez-vous", "like and subscribe",
                  "ترجمة نانسي", "اشتركوا في القناة", "شكرا للمشاهدة")


def _hallucination(texte: str) -> bool:
    bas = texte.lower()
    return any(h in bas for h in HALLUCINATIONS)


def _decoder(chemin: Path):
    """L'audio (webm, ogg, mp4, wav) en mono 16 kHz, flottants entre -1 et 1, comme l'attend Whisper."""
    import av
    import numpy as np

    reechantillonneur = av.audio.resampler.AudioResampler(format="s16", layout="mono", rate=16000)
    morceaux = []
    with av.open(str(chemin), mode="r") as conteneur:
        for trame in conteneur.decode(audio=0):
            morceaux += [t.to_ndarray() for t in reechantillonneur.resample(trame)]
        morceaux += [t.to_ndarray() for t in reechantillonneur.resample(None)]
    if not morceaux:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(morceaux, axis=1).reshape(-1).astype(np.float32) / 32768.0


def synthetiser(texte: str, langue: str) -> bytes:
    voix_locale = _charger_piper(_verifier_langue(langue))
    sortie = io.BytesIO()
    with wave.open(sortie, "wb") as fichier_wav:
        voix_locale.synthesize_wav(texte, fichier_wav)
    return sortie.getvalue()


def prechauffer() -> None:
    """Charge Whisper et les voix au démarrage (en arrière-plan) : la première dictée ne paie pas le chargement."""
    for charger in (_charger_whisper, *(lambda l=l: _charger_piper(l) for l in sorted(LANGUES))):
        try:
            charger()
        except ModeleVocalIndisponible:
            pass
