"""Les notes des outils (règle 2 de CLAUDE.md) : celles pour le visiteur, et celles qui s'adressent à l'agent.

La plateforme écrit parfois une consigne pour l'agent dans ses notes (« call zone_rules for the article and page »).
Campagne du 28/11 : Afifa l'a montrée au visiteur (« appelez `zone_rules` »). Une telle note reste une consigne pour
le modèle ; elle n'est ni montrée au visiteur ni exigée par le vérificateur.
"""
from __future__ import annotations

import re

POUR_L_AGENT = re.compile(r"\b(?:call|use|appel(?:er|le|lez)?)\s+`?[a-z]+_[a-z_]+", re.IGNORECASE)


def pour_l_agent(note: str) -> bool:
    return bool(POUR_L_AGENT.search(note))
