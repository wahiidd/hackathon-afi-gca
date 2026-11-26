"""Réglages communs à tous les tests.

Les tests sont nommés d'après l'exigence qu'ils prouvent : test_D_BNF9_… prouve D-BNF9 (voir docs/exigences.md).
"""
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]


@pytest.fixture
def racine() -> Path:
    """Dossier racine du dépôt gca-agents."""
    return RACINE
