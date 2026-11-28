"""Service vocal local d'Afifa : reconnaissance (faster-whisper) et synthèse (Piper), sur ce poste uniquement.

Langues : fr, en, ar, de, tr (le tunisien est lu avec la voix arabe, repli annoncé par Afifa).
Routes attendues par le front (VoiceService) et par les tests d'Ahmed (dev/afifa-2/tests/test_voice.py) :
  GET  /api/voice/status?langue=fr     → {"recognition", "speech", "ready"}
  POST /api/voice/transcribe?langue=fr → corps = audio brut (webm, ogg, mp4, wav) → {"text": "..."}
  POST /api/voice/speech               → {"text", "langue"} → audio/wav

Aucun service externe : l'audio est écrit dans un dossier temporaire, transcrit puis supprimé.
Lancement :  .venv\\Scripts\\python app.py   (écoute 127.0.0.1:8830 ; le serveur de dev Angular y renvoie /api/voice)
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

import voix

MAX_AUDIO_BYTES = 10 * 1024 * 1024      # 30 s d'audio compressé tiennent largement en dessous
MAX_TEXT = 3000

from contextlib import asynccontextmanager
import threading


@asynccontextmanager
async def _cycle(_app):
    threading.Thread(target=voix.prechauffer, daemon=True).start()     # modèles chargés pendant que le site démarre
    yield


app = FastAPI(title="Voix locale d'Afifa", lifespan=_cycle)


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT)
    langue: str = "fr"


def _langue(langue: str) -> str:
    return langue if langue in voix.LANGUES else "fr"


@app.get("/api/voice/status")
def statut_voix(langue: str = Query("fr")) -> dict[str, bool]:
    return voix.disponibilite(_langue(langue))


@app.post("/api/voice/transcribe")
async def transcrire_voix(request: Request, langue: str = Query("fr")) -> dict[str, str]:
    content_type = request.headers.get("content-type", "")
    media_type = content_type.split(";", 1)[0].strip().lower()
    if media_type not in voix._TYPES_AUDIO:
        raise HTTPException(415, f"Format audio non pris en charge : {media_type or 'inconnu'}")
    morceaux: list[bytes] = []
    taille = 0
    async for morceau in request.stream():
        taille += len(morceau)
        if taille > MAX_AUDIO_BYTES:
            raise HTTPException(413, "Enregistrement trop volumineux.")
        morceaux.append(morceau)
    try:
        texte = voix.transcrire(b"".join(morceaux), _langue(langue), media_type)
    except voix.ModeleVocalIndisponible as erreur:
        raise HTTPException(503, str(erreur)) from erreur
    except ValueError as erreur:
        raise HTTPException(415, str(erreur)) from erreur
    return {"text": texte}


@app.post("/api/voice/speech")
def synthese_vocale(requete: SpeechRequest) -> Response:
    try:
        audio = voix.synthetiser(requete.text, _langue(requete.langue))
    except voix.ModeleVocalIndisponible as erreur:
        raise HTTPException(503, str(erreur)) from erreur
    return Response(content=audio, media_type="audio/wav")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8830)
