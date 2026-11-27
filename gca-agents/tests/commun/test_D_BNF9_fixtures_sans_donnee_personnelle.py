"""D-BNF9 et règle 4 de CLAUDE.md : les réponses enregistrées de la plateforme (tests/fixtures/) n'apportent dans
Git aucune donnée personnelle ni de contrat : ni courriel, ni téléphone, ni champ de propriétaire ou de titulaire.
"""
import json
import re

import pytest

COURRIEL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TELEPHONE = re.compile(r"(?:\+|00)216[\s.-]?\d{2}[\s.-]?\d{3}[\s.-]?\d{3}")
# Une personne nommée, comme dans un titre du JORT « portant nomination de Mme … » (AGENTS.md §8)
PERSONNE = re.compile(r"\b(?:M\.|Mme|Mlle|Monsieur|Madame)\s+[A-ZÉÈ][\w'-]+|(?:السيد|السيدة)\s+\S+")
CLES_INTERDITES = {"owner", "owners", "promoteur", "promoteur_id", "lot_promoteur", "proprietaire", "titulaire",
                   "titulaires", "contract", "contrat", "cin", "rne", "telephone", "phone", "email"}


def cles_json(valeur):
    """Toutes les clés d'un document JSON, à toute profondeur."""
    if isinstance(valeur, dict):
        for cle, sous_valeur in valeur.items():
            yield cle
            yield from cles_json(sous_valeur)
    elif isinstance(valeur, list):
        for element in valeur:
            yield from cles_json(element)


def _fixtures(racine):
    return sorted((racine / "tests" / "fixtures" / "plateforme").glob("*.json"))


def test_il_y_a_des_fixtures(racine):
    assert len(_fixtures(racine)) >= 15


@pytest.mark.parametrize("motif", [COURRIEL, TELEPHONE, PERSONNE], ids=["courriel", "telephone", "personne"])
def test_aucun_courriel_ni_telephone(racine, motif):
    trouves = [(f.name, m.group()) for f in _fixtures(racine) for m in motif.finditer(f.read_text(encoding="utf-8"))]
    assert trouves == []


def test_aucun_champ_de_personne_ou_de_contrat(racine):
    trouves = [(f.name, c) for f in _fixtures(racine)
               for c in cles_json(json.loads(f.read_text(encoding="utf-8"))) if c.lower() in CLES_INTERDITES]
    assert trouves == []
