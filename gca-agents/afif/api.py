"""L'API d'Afif (architecture.md §9) : `POST /afif/chat` et `GET /sante`.

Lancer :  python -m afif.api        (écoute sur l'adresse de config/services.yaml : 127.0.0.1:8820, A-SEC)
Au démarrage, le modèle principal est préchargé en arrière-plan (décision Q29), comme pour Afifa.

Ajouter un écran ou une route (B30 à B39) : écrire un `APIRouter` dans son module, puis l'ajouter à la liste
ROUTEURS ci-dessous. Rien d'autre à changer ici. L'instance d'Afif est dans `request.app.state.afif`.
"""
from __future__ import annotations

import threading
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI

from commun.config import charger_config

from afif.commissions import routes as commissions
from afif.communication import chat
from afif.delais import routes as delais_routes
from afif.execution import routes as execution_routes
from afif.suivi import routes as suivi_routes
from afif.graphe.pipeline import Afif
from afif.plan import routes as plan_routes
from afif.veille import routes as veille
from afif.penalites import routes as penalites_routes
from afif.pieces import routes as pieces_routes
from afif.redaction import routes as redaction_routes
from afif.tableau import routes as tableau_routes
from afif import journal_routes
from afif.audit import PROFIL_INCONNU, profil_courant

# ---------------------------------------------------------------- routeurs d'Afif : une ligne par branche
ROUTEURS: list[APIRouter] = [
    chat.routeur,                 # B05 : POST /afif/chat
    plan_routes.routeur,          # B31 : GET /afif/plan-2026/controle
    delais_routes.routeur,        # B30 : GET /afif/delais/regles, /afif/delais/calcul
    penalites_routes.routeur,     # B33 : POST /afif/penalites
    redaction_routes.routeur,     # A-BF07 : POST /afif/projets/{modele} (projets à valider)
    commissions.routeur,          # B35 : /afif/commissions (référentiel, dossiers, événements)
    veille.routeur,               # B37 : /afif/veille (relevé du jour, validations du juriste)
    suivi_routes.routeur,         # B32 : GET /afif/suivi/ao/{row_no}, /afif/suivi/alertes
    execution_routes.routeur,     # B39 : GET /afif/execution, /afif/execution/{ref} (données fictives)
    tableau_routes.routeur,       # B36 : GET /afif/tableau-de-bord (page), /afif/tableau-de-bord/donnees (JSON)
    journal_routes.routeur,       # B38 : GET /afif/journal, POST /afif/journal/{log_id}/signalement
    pieces_routes.routeur,        # A-BF06 : GET /afif/pieces, POST /afif/pieces/controle
]
# ----------------------------------------------------------------


class ProfilAfif:
    """B38 (A-SEC) : le profil de démonstration de la requête (en-tête X-Afif-Profil) pour le journal d'audit.
    Middleware ASGI pur : la valeur suit la requête jusque dans les routes synchrones (contextvars)."""

    def __init__(self, app):
        self.app = app
        self.profils = set(charger_config(env={}).afif.profils)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        entetes = dict(scope.get("headers") or [])
        valeur = entetes.get(b"x-afif-profil", b"").decode("latin-1").strip()
        jeton = profil_courant.set(valeur if valeur in self.profils else PROFIL_INCONNU)
        try:
            await self.app(scope, receive, send)
        finally:
            profil_courant.reset(jeton)


def creer_app(afif: Afif | None = None) -> FastAPI:
    @asynccontextmanager
    async def cycle(app: FastAPI):
        if afif is None:
            app.state.afif = Afif.depuis_config()
            threading.Thread(target=app.state.afif.passerelle.prechauffer, daemon=True).start()
        yield

    app = FastAPI(title="Afif", description="Assistant interne des marchés publics de l'AFI (cahier [06])",
                  lifespan=cycle)
    app.state.afif = afif
    app.add_middleware(ProfilAfif)
    for routeur in ROUTEURS:
        app.include_router(routeur)

    @app.get("/sante")
    def sante() -> dict:
        return {"agent": "afif", "pret": app.state.afif is not None, "routes": [
            r.path for routeur in ROUTEURS for r in routeur.routes]}

    return app


def main() -> None:
    import uvicorn

    ecoute = charger_config().services.afif
    uvicorn.run(creer_app(), host=ecoute.hote, port=ecoute.port)


if __name__ == "__main__":
    main()
