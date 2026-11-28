"""Client minimal de l'API /api/chat d'Ollama, pour UN modèle et ses réglages (config/moteurs.yaml).

Toute panne devient LLMIndisponible, avec un motif court : la passerelle passe alors au niveau suivant.
L'adresse doit être locale (D-BNF9) : la vérification est refaite ici, même si la configuration l'a déjà faite.
"""
from __future__ import annotations

from typing import Any

import httpx

from commun.config import ModeleLLM, adresse_locale


class LLMIndisponible(Exception):
    """Le modèle n'a pas pu répondre : injoignable, trop lent, absent, ou réponse illisible."""


class ClientOllama:
    def __init__(self, url: str, reglages: ModeleLLM, keep_alive: str = "30m",
                 http: httpx.Client | None = None, transport: httpx.BaseTransport | None = None):
        if not adresse_locale(url):
            raise ValueError(f"D-BNF9 : « {url} » n'est pas une adresse locale ; aucun LLM externe")
        self.url = url.rstrip("/")
        self.reglages = reglages
        self.keep_alive = keep_alive
        self._http = http or httpx.Client(transport=transport)

    def charger(self, delai_s: float = 60) -> None:
        """Charge le modèle en mémoire sans rien générer (décision Q29 : préchargement au démarrage)."""
        try:
            reponse = self._http.post(f"{self.url}/api/generate", json={"model": self.reglages.modele,
                                                                        "keep_alive": self.keep_alive,
                                                                        "options": {"num_ctx": self.reglages.contexte}},
                                      timeout=delai_s)
        except httpx.HTTPError as e:
            raise LLMIndisponible(f"{self.reglages.modele} : chargement impossible ({type(e).__name__})") from e
        if reponse.status_code != 200:
            raise LLMIndisponible(f"{self.reglages.modele} : chargement impossible (HTTP {reponse.status_code})")

    def chat(self, messages: list[dict], delai_s: float, format: dict | None = None,
             tools: list[dict] | None = None, temperature: float | None = None) -> dict[str, Any]:
        """Un appel non diffusé ; rend la réponse complète d'Ollama (clé "message", durées, jetons)."""
        r = self.reglages
        corps: dict[str, Any] = {
            "model": r.modele, "messages": messages, "stream": False, "think": r.reflexion,
            "options": {"temperature": r.temperature if temperature is None else temperature, "top_p": r.top_p, "top_k": r.top_k, "min_p": r.min_p,
                        "presence_penalty": r.presence_penalty, "num_predict": r.max_jetons, "num_ctx": r.contexte},
            "keep_alive": self.keep_alive,
        }
        if format is not None:
            corps["format"] = format
        if tools:
            corps["tools"] = tools
        try:
            reponse = self._http.post(f"{self.url}/api/chat", json=corps, timeout=delai_s)
        except httpx.TimeoutException as e:
            raise LLMIndisponible(f"{r.modele} : délai de {delai_s:.0f} s dépassé") from e
        except httpx.HTTPError as e:
            raise LLMIndisponible(f"{r.modele} : Ollama injoignable à {self.url}") from e
        if reponse.status_code == 404:
            raise LLMIndisponible(f"{r.modele} : modèle absent (ollama pull {r.modele})")
        if reponse.status_code != 200:
            raise LLMIndisponible(f"{r.modele} : HTTP {reponse.status_code}")
        try:
            donnees = reponse.json()
            donnees["message"]["content"]
        except (ValueError, KeyError, TypeError) as e:
            raise LLMIndisponible(f"{r.modele} : réponse illisible") from e
        return donnees
