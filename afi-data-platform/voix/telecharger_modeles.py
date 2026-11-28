"""Télécharge une fois les modèles vocaux locaux (Whisper small int8 et voix Piper fr, en, ar, de, tr) depuis Hugging Face.

Usage :  .venv\\Scripts\\python telecharger_modeles.py
Environ 560 Mo au total. Ensuite, tout fonctionne hors ligne.
"""
from __future__ import annotations

import sys
from pathlib import Path

import httpx

from voix_config import (PIPER_MODEL_ROOT, PIPER_REPOSITORY, PIPER_REVISION, PIPER_VOICES, WHISPER_FILES,
                         WHISPER_MODEL_PATH, WHISPER_REPOSITORY)

HF = "https://huggingface.co"


def telecharger(url: str, cible: Path) -> None:
    if cible.is_file() and cible.stat().st_size > 0:
        print(f"déjà présent : {cible.name}")
        return
    cible.parent.mkdir(parents=True, exist_ok=True)
    partiel = cible.with_suffix(cible.suffix + ".part")
    # Reprise : une connexion lente ou coupée ne fait pas tout recommencer.
    for essai in range(20):
        deja = partiel.stat().st_size if partiel.is_file() else 0
        entetes = {"Range": f"bytes={deja}-"} if deja else {}
        try:
            with httpx.stream("GET", url, headers=entetes, follow_redirects=True, timeout=120) as r:
                if r.status_code == 416:          # déjà complet
                    break
                r.raise_for_status()
                if deja and r.status_code != 206:  # le serveur ne reprend pas : on recommence
                    deja = 0
                total = deja + int(r.headers.get("content-length", 0))
                recu = deja
                with partiel.open("ab" if deja else "wb") as f:
                    for morceau in r.iter_bytes(1 << 20):
                        f.write(morceau)
                        recu += len(morceau)
                        if total:
                            print(f"\r{cible.name} : {recu * 100 // total} %", end="", flush=True)
            break
        except httpx.HTTPError as erreur:
            print(f"\n{cible.name} : coupure ({erreur.__class__.__name__}), reprise {essai + 1}/20", flush=True)
    else:
        raise SystemExit(f"Échec du téléchargement de {cible.name}")
    partiel.replace(cible)
    print(f"\r{cible.name} : ok ({cible.stat().st_size // (1 << 20)} Mo)", flush=True)


def main() -> int:
    # Les voix de lecture d'abord (≈ 190 Mo) : elles suffisent pour que Afifa parle ; Whisper (≈ 480 Mo) ensuite.
    for langue in ("fr", "ar", "en", "de", "tr"):
        chemin = PIPER_VOICES[langue]
        for suffixe in (".json", ""):
            distant = f"{chemin}{suffixe}"
            telecharger(f"{HF}/{PIPER_REPOSITORY}/resolve/{PIPER_REVISION}/{distant}",
                        PIPER_MODEL_ROOT.joinpath(*Path(distant).parts))
    for nom in WHISPER_FILES:
        telecharger(f"{HF}/{WHISPER_REPOSITORY}/resolve/main/{nom}", WHISPER_MODEL_PATH / nom)
    return 0


if __name__ == "__main__":
    sys.exit(main())
