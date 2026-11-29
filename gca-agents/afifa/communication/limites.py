"""D-SEC : limite du nombre de requêtes (déni de service, essais de mot de passe).

Une fenêtre glissante d'une minute, en mémoire (un seul processus Afifa par poste) :
- messages au chat par conversation (session_id, sinon adresse du client) et pour tout le poste (protège Ollama,
  partagé : un message occupe le modèle plusieurs secondes) ;
- mots de passe faux sur le back-office, par adresse : au-delà, même le bon mot de passe attend la fin de la minute.
Au-delà de la limite : HTTP 429 avec l'en-tête Retry-After (secondes à attendre). Réglages : config/afifa.yaml, `limites`.
"""
from __future__ import annotations

import math
import threading
import time
from collections import deque
from typing import Callable


class Limiteur:
    def __init__(self, maximum: int, fenetre_s: float = 60.0, horloge: Callable[[], float] = time.monotonic):
        self.maximum, self.fenetre_s, self.horloge = maximum, fenetre_s, horloge
        self._traces: dict[str, deque[float]] = {}
        self._verrou = threading.Lock()

    def _purger(self, cle: str, maintenant: float) -> deque[float]:
        traces = self._traces.setdefault(cle, deque())
        while traces and traces[0] <= maintenant - self.fenetre_s:
            traces.popleft()
        if len(self._traces) > 10_000:                    # mémoire bornée : on oublie les clés sans requête récente
            for k in [k for k, v in self._traces.items() if not v and k != cle]:
                del self._traces[k]
        return traces

    def _attente(self, traces: deque[float], maintenant: float) -> int:
        if self.maximum <= 0 or len(traces) < self.maximum:
            return 0
        return max(1, math.ceil(traces[0] + self.fenetre_s - maintenant))

    def attente(self, cle: str) -> int:
        """Secondes à attendre avant une nouvelle requête (0 : permise), sans la compter."""
        with self._verrou:
            maintenant = self.horloge()
            return self._attente(self._purger(cle, maintenant), maintenant)

    def compter(self, cle: str) -> None:
        if self.maximum <= 0:
            return
        with self._verrou:
            maintenant = self.horloge()
            self._purger(cle, maintenant).append(maintenant)

    def essayer(self, cle: str) -> int:
        """Compte la requête si elle est permise ; rend 0, ou les secondes à attendre (rien n'est compté)."""
        with self._verrou:
            maintenant = self.horloge()
            traces = self._purger(cle, maintenant)
            attente = self._attente(traces, maintenant)
            if attente == 0 and self.maximum > 0:
                traces.append(maintenant)
            return attente
