"""D-BF24 : la question hors liste est ajoutée à l'analyse des besoins, anonymisée (D-BNF16, règle 4 de CLAUDE.md).

Un fichier JSONL local (var/, ignoré par Git), une ligne par demande : date, langue, motif, question anonymisée.
Ni identifiant de session, ni adresse IP, ni réponse : seulement ce qui sert à savoir quels services manquent.
Le cas d'utilisation « Consulter les besoins » (cahier [01], V.15) lira ce journal.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from commun.anonymiser import anonymiser

JOURNAL = Path(__file__).resolve().parents[2] / "var" / "besoins" / "services_hors_liste.jsonl"
journal = logging.getLogger("afifa.besoins")


def noter_besoin(question: str, langue: str, motif: str, chemin: Path = JOURNAL) -> dict | None:
    """Ajoute la ligne ; une erreur d'écriture ne doit jamais empêcher de répondre au visiteur."""
    ligne = {"date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "langue": langue, "motif": motif,
             "question": anonymiser(question)}
    try:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        with chemin.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    except OSError as e:
        journal.warning("besoin non noté (%s)", type(e).__name__)
        return None
    return ligne
