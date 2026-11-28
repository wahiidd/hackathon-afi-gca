"""Routes du journal d'audit d'Afif (B38, A-SEC, A-REC « test d'audit »), en lecture et en signalement seulement.

- `GET /afif/journal?limite=50&log_id=…&profil=…&type_demande=…&sorte=…&regle=…` : les dernières lignes, les plus récentes
  d'abord ; une ligne par réponse (question anonymisée, chemin, outils et sources datées, réponse, éléments « PROJET
  À VALIDER ») et une par signalement ; `regle=deadline-art104-file` : l'historique des calculs de cette règle
  (A-ANX2), chacun avec la version de la règle utilisée ;
- `POST /afif/journal/{log_id}/signalement` {"motif": "…"} : « signaler une réponse erronée » ; la réponse d'origine
  reste intacte (journal en ajout seul).
Les deux routes demandent le mot de passe d'un profil (afif/acces.py) : la lecture est réservée à la Direction
Générale, le signalement est ouvert aux deux profils et porte le profil authentifié. Afif n'écoute que sur 127.0.0.1.
Aucune route ne modifie ni ne supprime une ligne.
"""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from afif.acces import exiger_profil
from afif.audit import JournalAudit, LigneAudit
from afif.delais.routes import MOTIF_REGLE

routeur = APIRouter(tags=["journal d'audit"])


class Signalement(BaseModel):
    motif: str = Field(min_length=3, max_length=1000)


def _journal(request: Request) -> JournalAudit:
    journal = request.app.state.afif.journal_audit
    if journal is None:
        raise HTTPException(503, "journal d'audit non configuré")
    return journal


@routeur.get("/afif/journal", response_model=list[LigneAudit], dependencies=[Depends(exiger_profil("direction_generale"))],
             summary="Journal d'audit d'Afif : chaque réponse, ses outils, ses sources (A-SEC, A-REC)")
def lire(request: Request, limite: int = Query(50, ge=1, le=500), log_id: str | None = None,
         profil: str | None = None, type_demande: str | None = None,
         sorte: Literal["reponse", "signalement"] | None = None,
         regle: str | None = Query(None, pattern=MOTIF_REGLE)) -> list[LigneAudit]:
    return _journal(request).lire(limite=limite, log_id=log_id, profil=profil, type_demande=type_demande, sorte=sorte,
                                  regle=regle)


@routeur.post("/afif/journal/{log_id}/signalement", status_code=201,
              summary="Signaler une réponse erronée (A-SEC) : une ligne de plus, rien n'est modifié")
def signaler(request: Request, log_id: str, corps: Signalement,
             profil: str = Depends(exiger_profil())) -> dict:
    identifiant = _journal(request).signaler(log_id, corps.motif, profil)
    if identifiant is None:
        raise HTTPException(404, "réponse inconnue dans le journal")
    return {"id": identifiant, "log_id": log_id, "sorte": "signalement"}
