"""API de Dalila 2.0 et service du front.

Lancement :  uv run uvicorn app:app --reload --app-dir backend
puis ouvrir http://localhost:8000
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import agent
import donnees

app = FastAPI(title="Dalila 2.0 · équipe GCA")


class Question(BaseModel):
    message: str = Field(max_length=500)          # même limite que POST /carte/chatbot
    historique: list[dict] = Field(default_factory=list, max_length=20)
    langue: str = "fr"


@app.get("/api/zones")
def liste_zones():
    """Zones publiques pour la carte. Aucune donnée personnelle."""
    return [{k: z[k] for k in ("id", "nom_fr", "nom_ar", "gouvernorat", "lat", "lng", "lots_dispo", "lots_total",
                               "prix", "prix_subventionne", "taux_subvention", "distances_km")}
            for z in donnees.zones()]


@app.get("/api/zones/{zone_id}/lots")
def lots(zone_id: int):
    if not donnees.zone(zone_id):
        raise HTTPException(404, "Zone inconnue")
    return donnees.lots_disponibles(zone_id)


@app.post("/api/chat")
def chat(q: Question):
    try:
        return agent.repondre(q.message, q.historique)
    except Exception:   # BNF4 : jamais d'erreur brute à l'usager
        return {"message": "Je rencontre un souci technique. Vous pouvez contacter l'AFI au +216 71 260 124 "
                           "ou réessayer dans un instant.", "etapes": [], "criteres": {}, "sources": []}


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent.parent / "frontend", html=True), name="front")
