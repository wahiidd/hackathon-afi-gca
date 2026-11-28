# Voix locale d'Afifa

Reconnaissance vocale (faster-whisper small, int8, CPU) et lecture des réponses (Piper : voix fr, en, ar),
**entièrement sur ce poste** : aucun service externe (règle n° 1 de l'équipe, D-BNF9).

Moteur repris du travail d'Ahmed (`dev/afifa-2/backend/voix.py`, branche `feat/D-afifa-landing-voice-guide`).
Les routes suivent ses tests (`tests/test_voice.py`).

## Installation (une fois, Python 3.11 ou 3.12)

```powershell
cd voix
py -3.11 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python telecharger_modeles.py     # ≈ 560 Mo, dans voix/models/ (ignoré par Git)
```

## Lancement

```powershell
.venv\Scripts\python app.py      # écoute 127.0.0.1:8830
```

Le serveur de dev Angular (`npm start`) renvoie `/api/voice/*` vers ce service (`proxy.conf.json`).
Sans ce service, le site reste utilisable : la lecture passe par les voix installées sur le poste, et le micro
indique que la reconnaissance locale n'est pas installée.

| Route | Rôle |
|---|---|
| `GET /api/voice/status?langue=fr` | `{recognition, speech, ready}` : modèles présents ou non |
| `POST /api/voice/transcribe?langue=fr` | corps = audio brut (webm, ogg, mp4, wav, 10 Mo max) → `{"text": "…"}` |
| `POST /api/voice/speech` | `{"text", "langue"}` → `audio/wav` |

Tests : `.venv\Scripts\python -m pytest tests`
