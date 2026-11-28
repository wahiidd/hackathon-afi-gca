"""Mot de passe local des profils d'Afif (A-SEC), pour le journal d'audit et les saisies d'administration.

    @routeur.get("/afif/journal", dependencies=[Depends(exiger_profil("direction_generale"))])

- L'appelant envoie `Authorization: Bearer <mot de passe>` ; le profil est celui dont c'est le mot de passe
  (AFIF_AGENT_PASSWORD ou AFIF_DG_PASSWORD dans gca-agents/.env, jamais dans Git) : l'en-tête `X-Afif-Profil`,
  déclaratif, ne donne aucun droit.
- Fermé par défaut : sans mot de passe configuré (ou deux mots de passe identiques) : 503 ; mot de passe absent ou
  faux : 401 ; bon mot de passe mais profil non permis : 403. Même principe que le back-office d'Afifa.
- Protection de démonstration, sur 127.0.0.1 seulement : pas de comptes nominatifs ni de limite d'essais.
"""
from __future__ import annotations

import secrets
from collections.abc import Callable

from fastapi import Header, HTTPException, Request

PROFILS = ("agent_marches", "direction_generale")
VARIABLES = {"agent_marches": "AFIF_AGENT_PASSWORD", "direction_generale": "AFIF_DG_PASSWORD"}


def _mots_de_passe(request: Request) -> dict[str, bytes]:
    s = request.app.state.afif.config.secrets
    valeurs = {"agent_marches": s.afif_agent_password, "direction_generale": s.afif_dg_password}
    return {profil: v.get_secret_value().encode("utf-8") for profil, v in valeurs.items()
            if v is not None and v.get_secret_value()}


def exiger_profil(*permis: str) -> Callable[..., str]:
    """La dépendance FastAPI qui rend le profil authentifié, parmi `permis` (tous les profils si rien n'est dit)."""
    permis = permis or PROFILS

    def verifier(request: Request,
                 authorization: str | None = Header(None, description="Bearer <mot de passe du profil>")) -> str:
        configures = _mots_de_passe(request)
        if not configures or len(set(configures.values())) != len(configures):
            noms = " et ".join(VARIABLES.values())
            raise HTTPException(503, f"accès fermé : définissez {noms} (deux mots de passe différents) dans .env")
        schema, _, donne = (authorization or "").partition(" ")
        donne = donne.strip().encode("utf-8") if schema == "Bearer" else b""
        profil = None
        for nom, attendu in configures.items():            # tous comparés, en temps constant
            if secrets.compare_digest(donne, attendu):
                profil = nom
        if profil is None:
            raise HTTPException(401, "mot de passe du profil manquant ou faux",
                                headers={"WWW-Authenticate": "Bearer"})
        if profil not in permis:
            raise HTTPException(403, f"réservé au profil : {', '.join(permis)}")
        return profil

    return verifier
