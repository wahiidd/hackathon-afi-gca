"""Routes du back-office d'Afifa (`/afifa/admin/...`), consommées par le front de l'agent de l'AFI.

Protégées par le mot de passe local `AFIFA_ADMIN_PASSWORD` (.env, jamais dans Git), envoyé par le front dans
l'en-tête `Authorization: Bearer <mot de passe>`. Sans mot de passe configuré, les routes restent fermées (503).
La logique est dans `afifa/backoffice/` ; ici, seulement HTTP. Le contrat est publié par FastAPI (`/docs`).
"""
from __future__ import annotations

import secrets
from collections.abc import Callable

from fastapi import APIRouter, Depends, Header, HTTPException

from afifa.backoffice import sources as bo_sources
from commun.config import Config
from commun.plateforme import ClientPlateforme, ErreurPlateforme


def verifier_admin(config: Callable[[], Config]) -> Callable:
    def _verifier(authorization: str | None = Header(None, description="Bearer <AFIFA_ADMIN_PASSWORD>")) -> None:
        attendu = config().secrets.afifa_admin_password
        if attendu is None or not attendu.get_secret_value():
            raise HTTPException(503, "back-office fermé : AFIFA_ADMIN_PASSWORD n'est pas défini dans .env")
        donne = (authorization or "").removeprefix("Bearer ").strip()
        if not secrets.compare_digest(donne.encode("utf-8"), attendu.get_secret_value().encode("utf-8")):
            raise HTTPException(401, "mot de passe d'administration manquant ou faux",
                                headers={"WWW-Authenticate": "Bearer"})
    return _verifier


def routes_admin(config: Callable[[], Config], plateforme: Callable[[], ClientPlateforme]) -> APIRouter:
    r = APIRouter(prefix="/afifa/admin", tags=["back-office"], dependencies=[Depends(verifier_admin(config))])

    relances = bo_sources.SuiviRelances()

    @r.get("/sources", response_model=bo_sources.TableauSources,
           summary="D-BF15 : état de chaque source (dernière lecture, échec, prochaine lecture, relance)")
    def etat_des_sources(tous: bool = False) -> bo_sources.TableauSources:
        client = plateforme()
        try:
            return bo_sources.tableau(client.fraicheur(), client.taches(), client.controles(),
                                      agent=None if tous else "afifa", relances=relances.etat())
        except ErreurPlateforme as e:
            raise HTTPException(502, f"plateforme indisponible : {e}") from None

    @r.post("/sources/{source_id}/relancer", response_model=bo_sources.ResultatRelance, status_code=202,
            summary="D-BF15 : relancer la lecture d'une source (en arrière-plan ; suivre l'état par GET /sources)")
    def relancer(source_id: str, attendre: bool = False) -> bo_sources.ResultatRelance:
        client = plateforme()
        try:
            if source_id not in {e.source_id for e in client.fraicheur()}:
                raise HTTPException(404, f"source inconnue : {source_id}")
        except ErreurPlateforme as e:
            raise HTTPException(502, f"plateforme indisponible : {e}") from None
        relance = relances.demander(source_id, client.relancer, attendre=attendre)
        if attendre:
            relance = relances.etat()[source_id]
        return bo_sources.ResultatRelance(source=source_id, relance=relance, message={
            "en_cours": "relance demandée : la plateforme relit la source ; suivre l'état par GET /afifa/admin/sources",
            "terminee": "relance terminée", "echec": "la relance a échoué : voir le message"}[relance.statut])

    return r
