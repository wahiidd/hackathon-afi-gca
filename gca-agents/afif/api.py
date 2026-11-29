"""L'API d'Afif : `POST /afif/chat`, appelée par l'ERP AFIF (jamais directement par le navigateur).

Lancer :  python -m afif.api        (écoute sur l'adresse de config/afif.yaml, port 8820)

L'ERP envoie le message, l'utilisateur et un jeton de 10 minutes ; Afif lit l'ERP par son serveur MCP avec ce
jeton, donc avec les droits de cet utilisateur et rien de plus (A-SEC, décision Q98).
"""
from __future__ import annotations

import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI

from afif.config import charger_config_afif
from afif.contrat import ReponseChat, RequeteChat
from afif.pipeline import Afif


def creer_app(afif: Afif | None = None) -> FastAPI:
    etat: dict = {"afif": afif}

    @asynccontextmanager
    async def cycle(_app: FastAPI):
        if etat["afif"] is None:
            etat["afif"] = Afif.depuis_config()
            threading.Thread(target=etat["afif"].passerelle.prechauffer, daemon=True).start()
        yield

    app = FastAPI(title="Afif", description="Assistant interne des marchés de l'AFI (cahier [06]), sur l'ERP AFIF. "
                  "Appelé par l'ERP : `POST /afif/chat`.", lifespan=cycle)

    @app.post("/afif/chat", response_model=ReponseChat)
    def discuter(requete: RequeteChat) -> ReponseChat:
        return etat["afif"].repondre(requete)

    @app.get("/sante")
    def sante() -> dict:
        agent = etat["afif"]
        return {"agent": "afif", "pret": agent is not None, "erp": agent.config.erp.mcp_url if agent else None}

    return app


def main() -> None:
    import uvicorn

    ecoute = charger_config_afif().afif
    uvicorn.run(creer_app(), host=ecoute.hote, port=ecoute.port)


if __name__ == "__main__":
    main()
