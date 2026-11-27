"""Un faux Ollama pour les tests (décision Q3 : LLM factice pour les tests, sur tous les postes).

Il répond comme l'API /api/chat d'Ollama, selon un scénario écrit dans le test, et garde chaque requête reçue.
Aucun vrai modèle, aucun réseau : les tests tournent aussi sur un PC sans Ollama.

    moteurs = charger_config().moteurs
    faux = OllamaFactice({moteurs.llm.principal.modele: [panne()], moteurs.llm.secours.modele: [texte("Bonjour")]})
    passerelle = Passerelle(moteurs, transport=faux.transport())

Chaque modèle reçoit ses réponses dans l'ordre ; la dernière se répète si le scénario est épuisé.
"""
from __future__ import annotations

import json
from collections.abc import Callable

import httpx

Reponse = Callable[[dict], httpx.Response]


def texte(contenu: str, jetons: int = 12) -> Reponse:
    """Une réponse en texte (ou en JSON, pour une sortie structurée)."""
    def repondre(corps: dict) -> httpx.Response:
        return httpx.Response(200, json={
            "model": corps["model"], "done": True, "done_reason": "stop",
            "message": {"role": "assistant", "content": contenu},
            "total_duration": 1_000_000_000, "load_duration": 0, "eval_count": jetons})
    return repondre


def outils(appels: list[tuple[str, dict | str]], contenu: str = "") -> Reponse:
    """Une réponse où le modèle demande des appels d'outils : [(nom, arguments), …]."""
    def repondre(corps: dict) -> httpx.Response:
        return httpx.Response(200, json={
            "model": corps["model"], "done": True, "done_reason": "stop", "eval_count": 20,
            "message": {"role": "assistant", "content": contenu, "tool_calls": [
                {"id": f"call_{i}", "function": {"index": i, "name": nom, "arguments": args}}
                for i, (nom, args) in enumerate(appels)]}})
    return repondre


def coupee(contenu: str) -> Reponse:
    """Une réponse arrêtée par le plafond de jetons (done_reason « length ») : le modèle bouclait."""
    def repondre(corps: dict) -> httpx.Response:
        return httpx.Response(200, json={
            "model": corps["model"], "done": True, "done_reason": "length",
            "message": {"role": "assistant", "content": contenu}, "eval_count": corps["options"]["num_predict"]})
    return repondre


def panne() -> Reponse:
    """Ollama ne répond pas (arrêté, mauvaise adresse)."""
    def repondre(corps: dict) -> httpx.Response:
        raise httpx.ConnectError("connexion refusée")
    return repondre


def lent() -> Reponse:
    """Ollama met trop de temps à répondre."""
    def repondre(corps: dict) -> httpx.Response:
        raise httpx.ReadTimeout("délai dépassé")
    return repondre


def absent() -> Reponse:
    """Le modèle n'est pas téléchargé (ollama pull manquant)."""
    def repondre(corps: dict) -> httpx.Response:
        return httpx.Response(404, json={"error": f"model '{corps['model']}' not found"})
    return repondre


def erreur_serveur() -> Reponse:
    def repondre(corps: dict) -> httpx.Response:
        return httpx.Response(500, json={"error": "internal error"})
    return repondre


class OllamaFactice:
    """Faux serveur Ollama : scénario par modèle, requêtes gardées dans `requetes`."""

    def __init__(self, scenario: dict[str, list[Reponse]]):
        self.scenario = {modele: list(reponses) for modele, reponses in scenario.items()}
        self.requetes: list[dict] = []
        self.chemins: list[str] = []

    def __call__(self, requete: httpx.Request) -> httpx.Response:
        corps = json.loads(requete.content or b"{}")
        self.requetes.append(corps)
        self.chemins.append(requete.url.path)
        reponses = self.scenario.get(corps.get("model"))
        if not reponses:
            return absent()(corps)
        reponse = reponses.pop(0) if len(reponses) > 1 else reponses[0]
        return reponse(corps)

    def modeles_appeles(self) -> list[str]:
        return [r["model"] for r in self.requetes]

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self)
