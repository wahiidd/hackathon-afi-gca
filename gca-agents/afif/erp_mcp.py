"""Client MCP de l'ERP AFIF (décision Q98) : la seule porte d'Afif vers l'ERP.

Le serveur (dev/AFIF/afif-erp/src/mcp.js) parle MCP en « Streamable HTTP » sans état : chaque requête JSON-RPC
est un POST sur /mcp, avec le jeton court que l'ERP a créé pour l'utilisateur connecté (Authorization: Bearer).
Ce client est volontairement minimal et synchrone, comme la passerelle LLM : httpx seulement, aucune dépendance
de plus. Il ne fait que trois choses :
- lister les outils que l'ERP accorde au rôle de l'utilisateur (`tools/list`) ;
- les convertir au format d'outils d'Ollama (le `inputSchema` est déjà un schéma JSON) ;
- appeler un outil (`tools/call`) et rendre son résultat comme une EnveloppeOutil, pour que le vérificateur
  de commun/verificateur contrôle chaque chiffre (D-BNF1, A-BF02).

Exigences servies : A-SEC (jeton par utilisateur, outils filtrés par rôle, aucune écriture directe),
A-BF18 (l'ERP n'offre que des outils de lecture, de calcul et de proposition).
"""
from __future__ import annotations

import itertools
import json
import uuid
from datetime import datetime, timezone
from typing import Any

import httpx

from commun.contrats import EnveloppeOutil

VERSION_PROTOCOLE = "2025-06-18"


class ERPIndisponible(Exception):
    """L'ERP ne répond pas, refuse le jeton ou renvoie une réponse illisible."""


class ErreurOutil(Exception):
    """L'ERP a refusé l'appel (projet introuvable, proposition invalide…) : un message à montrer tel quel."""


class ClientERP:
    def __init__(self, url: str, jeton: str, delai_s: float = 15, transport: httpx.BaseTransport | None = None):
        self.url = url
        self._http = httpx.Client(transport=transport, timeout=delai_s, headers={
            "Authorization": f"Bearer {jeton}",
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            "MCP-Protocol-Version": VERSION_PROTOCOLE,
        })
        self._ids = itertools.count(1)
        self._outils: list[dict] | None = None

    def fermer(self) -> None:
        self._http.close()

    # -------------------------------------------------- JSON-RPC

    def _rpc(self, methode: str, params: dict | None = None) -> Any:
        corps = {"jsonrpc": "2.0", "id": next(self._ids), "method": methode, "params": params or {}}
        try:
            r = self._http.post(self.url, json=corps)
        except httpx.HTTPError as e:
            raise ERPIndisponible(f"ERP injoignable à {self.url} : {e}") from None
        if r.status_code == 401:
            raise ERPIndisponible("jeton refusé par l'ERP (absent ou expiré)")
        if r.status_code >= 400:
            raise ERPIndisponible(f"ERP : HTTP {r.status_code}")
        message = _lire_message(r)
        if "error" in message:
            raise ERPIndisponible(f"ERP : {message['error'].get('message', message['error'])}")
        return message.get("result")

    # -------------------------------------------------- outils

    def lister_outils(self) -> list[dict]:
        """Les outils MCP accordés à ce rôle : [{name, description, inputSchema, annotations}, …]."""
        if self._outils is None:
            self._outils = list((self._rpc("tools/list") or {}).get("tools", []))
        return self._outils

    def outils_ollama(self, permis: list[str] | None = None) -> list[dict]:
        """Les outils au format d'Ollama, restreints à `permis` (config/afif.yaml) quand il est donné."""
        out = []
        for o in self.lister_outils():
            if permis is not None and o["name"] not in permis:
                continue
            schema = dict(o.get("inputSchema") or {"type": "object", "properties": {}})
            schema.pop("$schema", None)
            out.append({"type": "function", "function": {
                "name": o["name"], "description": o.get("description", ""), "parameters": schema}})
        return out

    def appeler(self, nom: str, arguments: dict | None = None) -> EnveloppeOutil:
        """Appelle un outil de l'ERP ; rend l'enveloppe (données, sources datées, notes)."""
        resultat = self._rpc("tools/call", {"name": nom, "arguments": arguments or {}}) or {}
        texte = "".join(c.get("text", "") for c in resultat.get("content", []) if c.get("type") == "text")
        if resultat.get("isError"):
            raise ErreurOutil(texte or f"l'outil {nom} a échoué")
        brut = resultat.get("structuredContent")
        if brut is None:
            try:
                brut = json.loads(texte)
            except ValueError:
                raise ERPIndisponible(f"résultat illisible pour {nom}") from None
        brut.setdefault("tool", nom)
        brut["appel_id"] = brut.get("appel_id") or uuid.uuid4().hex[:12]
        brut["recu_le"] = brut.get("recu_le") or datetime.now(timezone.utc).isoformat()
        return EnveloppeOutil.model_validate(brut)


def _lire_message(r: httpx.Response) -> dict:
    """La réponse JSON-RPC : en JSON direct, ou dans un flux SSE (lignes « data: … »)."""
    if r.headers.get("content-type", "").startswith("text/event-stream"):
        for ligne in r.text.splitlines():
            if ligne.startswith("data:"):
                try:
                    message = json.loads(ligne[5:].strip())
                except ValueError:
                    continue
                if "result" in message or "error" in message:
                    return message
        raise ERPIndisponible("flux SSE sans réponse")
    try:
        return r.json()
    except ValueError:
        raise ERPIndisponible("réponse de l'ERP illisible") from None
