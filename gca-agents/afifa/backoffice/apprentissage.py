"""D-BF21 (et BF19, BNF15) : ce qu'Afifa a appris, consultable par l'agent de l'AFI, avec annulation a posteriori.

Critère du cahier [01] (BF21) : « un ajout annulé n'est plus utilisé dans les réponses suivantes ». Le registre et le
journal sont ceux de B19 (var/apprentissage/) ; ici, seulement la vue pour le front.
"""
from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel

from afifa.apprentissage.registre import Ajout, Registre


class VueApprentissage(BaseModel):
    genere_le: datetime
    version: int
    resume: dict[str, int]             # publie, rejete, annule → nombre
    ajouts: list[Ajout]                # les plus récents d'abord ; chaque ajout porte ses 6 contrôles
    journal: list[dict]                # derniers événements (publication, rejet, annulation, retour)


def vue(registre: Registre, journal: list[dict], derniers: int = 100) -> VueApprentissage:
    ajouts = sorted(registre.ajouts, key=lambda a: a.date, reverse=True)
    resume = {s: sum(a.statut == s for a in ajouts) for s in ("publie", "rejete", "annule")}
    return VueApprentissage(genere_le=datetime.now(timezone.utc), version=registre.version, resume=resume,
                            ajouts=ajouts, journal=list(reversed(journal))[:derniers])
