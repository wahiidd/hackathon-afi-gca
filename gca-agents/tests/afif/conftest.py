"""Faux ERP (serveur MCP rejoué depuis tests/fixtures/erp_mcp/) et Afif branché dessus, avec un faux Ollama et la
plateforme rejouée (tests/fixtures/plateforme/, réponses réelles, Q101).

Les fixtures sont des réponses réelles du serveur MCP de l'ERP AFIF (dev/AFIF/afif-erp/src/mcp.js), comptes de
démo, enregistrées le 29/11/2026. Aucun ERP, aucun Ollama, aucun réseau : les tests tournent sur tous les postes.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import httpx
import pytest

from afif.config import charger_config_afif
from afif.contrat import RequeteChat
from afif.erp_mcp import ClientERP
from afif.pipeline import Afif
from commun.config import charger_config
from commun.llm.factice import OllamaFactice, panne
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme
from tests.conftest import PlateformeEnregistree

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "erp_mcp"
MOTEURS = charger_config(env={}).moteurs
PRINCIPAL, SECOURS = MOTEURS.llm.principal.modele, MOTEURS.llm.secours.modele
JETON = "jeton-de-test-0123456789"


class ERPFactice:
    """Un faux serveur MCP : rejoue tools/list et tools/call ; les outils propose_* créent une proposition en
    mémoire (comme erp.proposals) et ne touchent à rien d'autre. Garde chaque appel dans `appels`."""

    def __init__(self, compte: str = "agent", jeton: str = JETON):
        f = json.loads((FIXTURES / f"{compte}.json").read_text(encoding="utf-8"))
        self.outils, self.resultats, self.jeton = f["tools"], f["results"], jeton
        self.appels: list[tuple[str, dict]] = []
        self.propositions: list[dict] = []

    def __call__(self, requete: httpx.Request) -> httpx.Response:
        if requete.headers.get("authorization") != f"Bearer {self.jeton}":
            return httpx.Response(401, json={"jsonrpc": "2.0", "error": {"code": -32001, "message": "token"}, "id": None})
        corps = json.loads(requete.content)
        rid, methode, params = corps["id"], corps["method"], corps.get("params", {})
        if methode == "tools/list":
            return self._ok(rid, {"tools": self.outils})
        nom, args = params["name"], params.get("arguments", {})
        self.appels.append((nom, args))
        if nom not in {o["name"] for o in self.outils}:
            return self._ok(rid, {"isError": True, "content": [{"type": "text", "text": f"Tool {nom} not found"}]})
        if nom.startswith("propose_"):
            requis = self._schema(nom).get("required", [])
            if any(r not in args for r in requis):
                return self._ok(rid, {"isError": True, "content": [{"type": "text", "text": "Invalid arguments"}]})
            payload = {k: v for k, v in args.items() if k != "rationale"}
            p = {"id": 100 + len(self.propositions), "kind": nom.removeprefix("propose_"), "payload": payload,
                 "label": f"Proposition {nom}", "rationale": args.get("rationale"), "status": "proposed"}
            self.propositions.append(p)
            env = {"tool": nom, "data": p, "sources": [self._source()], "notes": [
                "Proposition à valider : rien n'est appliqué tant que l'agent ne clique pas sur « Appliquer »."],
                "params": payload}
        else:
            env = self.resultats.get(nom) or {"tool": nom, "data": [], "sources": [self._source()], "notes": []}
        return self._ok(rid, {"content": [{"type": "text", "text": json.dumps(env)}], "structuredContent": env})

    def _schema(self, nom: str) -> dict:
        return next(o for o in self.outils if o["name"] == nom)["inputSchema"]

    @staticmethod
    def _source() -> dict:
        return {"source_id": "afif_erp", "last_success": "2026-11-29T05:00:00Z", "data_as_of": "2026-11-29T05:00:00Z",
                "state": "ok"}

    @staticmethod
    def _ok(rid, result) -> httpx.Response:
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": rid, "result": result})

    def noms_appeles(self) -> list[str]:
        return [n for n, _ in self.appels]


def creer_afif(erp: ERPFactice, scenario: dict | None = None,
               plateforme: PlateformeEnregistree | httpx.MockTransport | None = None) -> tuple[Afif, OllamaFactice]:
    """Afif sur le faux ERP et la plateforme rejouée ; sans scénario, Ollama est en panne (repli sans IA)."""
    faux = OllamaFactice(scenario or {PRINCIPAL: [panne()], SECOURS: [panne()]})
    config = charger_config_afif(env={})
    plateforme = plateforme or PlateformeEnregistree()
    transport = plateforme if isinstance(plateforme, httpx.MockTransport) else plateforme.transport()
    afif = Afif(config, Passerelle(MOTEURS, transport=faux.transport()),
                fabrique_client=lambda jeton: ClientERP(config.erp.mcp_url, jeton, transport=httpx.MockTransport(erp)),
                aujourd_hui=lambda: date(2026, 11, 29),
                fabrique_plateforme=lambda: ClientPlateforme("afif", url="http://127.0.0.1:8800", delai_s=5,
                                                             transport=transport))
    return afif, faux


def requete(message: str, role: str = "agent", lang: str | None = None, jeton: str = JETON) -> RequeteChat:
    return RequeteChat(message=message, lang=lang, user={"id": 9, "role": role, "display_name": "Agent 3"},
                       erp={"token": jeton})


@pytest.fixture
def erp() -> ERPFactice:
    return ERPFactice()
