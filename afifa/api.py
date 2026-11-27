"""L'API d'Afifa (D-BNF11, D-FLX) : `POST /carte/chatbot` (compatible Dalila) et `POST /afifa/chat`, même contrat.

Lancer :  python -m afifa.api        (écoute sur l'adresse de config/services.yaml, port 8810)
Au démarrage, le modèle principal est préchargé en arrière-plan (décision Q29).
"""
from __future__ import annotations

import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI

from afifa.communication.contrat import ReponseChat, RequeteChat
from afifa.graphe.pipeline import Afifa


def creer_app(afifa: Afifa | None = None) -> FastAPI:
    etat: dict = {"afifa": afifa}

    @asynccontextmanager
    async def cycle(_app: FastAPI):
        if etat["afifa"] is None:
            etat["afifa"] = Afifa.depuis_config()
            threading.Thread(target=etat["afifa"].passerelle.prechauffer, daemon=True).start()
        yield

    app = FastAPI(title="Afifa", description="Agente des investisseurs de l'AFI (cahier [01])", lifespan=cycle)

    def discuter(requete: RequeteChat) -> ReponseChat:
        return etat["afifa"].repondre(requete)

    app.post("/carte/chatbot", response_model=ReponseChat, summary="Contrat de Dalila (D-BNF11)")(discuter)
    app.post("/afifa/chat", response_model=ReponseChat, summary="Même contrat")(discuter)

    @app.get("/sante")
    def sante() -> dict:
        agent = etat["afifa"]
        return {"agent": "afifa", "pret": agent is not None,
                "vocabulaire": bool(agent and agent.vocabulaire)}

    return app


def main() -> None:
    import uvicorn

    from commun.config import charger_config
    ecoute = charger_config().services.afifa
    uvicorn.run(creer_app(), host=ecoute.hote, port=ecoute.port)


if __name__ == "__main__":
    main()
