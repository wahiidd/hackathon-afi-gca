"""L'API d'Afifa (D-BNF11, D-FLX) : `POST /carte/chatbot` (compatible Dalila) et `POST /afifa/chat`, même contrat.

Lancer :  python -m afifa.api        (écoute sur l'adresse de config/services.yaml, port 8810)
Au démarrage, le modèle principal est préchargé en arrière-plan (décision Q29).
"""
from __future__ import annotations

import threading
import time
from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from afifa.communication.admin import Chemins, routes_admin
from afifa.communication.contrat import ReponseChat, RequeteChat
from afifa.communication.graphe import routes_graphe
from afifa.communication.limites import Limiteur
from afifa.graphe.pipeline import Afifa
from commun.config import charger_config


def creer_app(afifa: Afifa | None = None, chemins_backoffice: Chemins | None = None) -> FastAPI:
    etat: dict = {"afifa": afifa}

    @asynccontextmanager
    async def cycle(_app: FastAPI):
        if etat["afifa"] is None:
            etat["afifa"] = Afifa.depuis_config()
            threading.Thread(target=etat["afifa"].passerelle.prechauffer, daemon=True).start()
            minutes = etat["afifa"].config.afifa.rechauffage_minutes
            if minutes:                                  # Q93 : le modèle principal reste chargé (essai du 29/11)
                def rechauffer(agent=etat["afifa"], pause=minutes * 60) -> None:
                    while True:
                        time.sleep(pause)
                        agent.passerelle.prechauffer()
                threading.Thread(target=rechauffer, daemon=True).start()
        yield

    app = FastAPI(title="Afifa", description="Agente des investisseurs de l'AFI (cahier [01]). Chat : "
                  "`POST /carte/chatbot`. Back-office de l'agent de l'AFI : `/afifa/admin/...` (mot de passe local).",
                  lifespan=cycle)
    origines = (afifa.config if afifa is not None else charger_config()).services.afifa.origines_front
    if origines:                                     # front de la carte (Walid) : appels depuis le navigateur
        app.add_middleware(CORSMiddleware, allow_origins=origines, allow_methods=["GET", "POST"],
                           allow_headers=["Authorization", "Content-Type"])
    limites = (afifa.config if afifa is not None else charger_config()).afifa.limites      # D-SEC
    par_conversation = Limiteur(limites.messages_par_minute_conversation)
    pour_le_poste = Limiteur(limites.messages_par_minute_total)
    app.include_router(routes_admin(lambda: etat["afifa"], chemins_backoffice,
                                    Limiteur(limites.essais_admin_par_minute)))
    app.include_router(routes_graphe(lambda: etat["afifa"]))

    def discuter(requete: RequeteChat, http: Request) -> ReponseChat:
        cle = requete.session_id or (http.client.host if http.client else "inconnu")
        attente = par_conversation.attente(cle) or pour_le_poste.attente("poste")
        if attente:                                   # D-SEC : rien n'est compté ni envoyé au modèle
            raise HTTPException(429, f"Trop de messages en peu de temps : réessayez dans {attente} s.",
                                headers={"Retry-After": str(attente)})
        par_conversation.compter(cle)
        pour_le_poste.compter("poste")
        return etat["afifa"].repondre(requete)

    app.post("/carte/chatbot", response_model=ReponseChat, summary="Contrat de Dalila (D-BNF11)")(discuter)
    app.post("/afifa/chat", response_model=ReponseChat, summary="Même contrat")(discuter)

    @app.get("/afifa/demo", response_class=HTMLResponse, include_in_schema=False)
    def demo() -> str:
        """Page de test : discuter avec Afifa dans un navigateur, sans front (tableaux, graphiques, boutons)."""
        return (Path(__file__).parent / "communication" / "demo.html").read_text(encoding="utf-8")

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
