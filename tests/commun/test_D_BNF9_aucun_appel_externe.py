"""D-BNF9 : aucune donnée envoyée à un service externe. La passerelle LLM refuse toute adresse non locale, même
passée directement, et le code ne contient aucune adresse internet en dur.
"""
import re

import pytest

from commun.config import charger_config
from commun.llm.ollama import ClientOllama

ADRESSE = re.compile(r"https?://([A-Za-z0-9.-]+)")
HOTES_PERMIS = {"localhost", "127.0.0.1", "host.docker.internal"}


@pytest.mark.parametrize("url", ["https://api.openai.com", "https://generativelanguage.googleapis.com",
                                 "http://8.8.8.8:11434"])
def test_le_client_ollama_refuse_une_adresse_externe(url):
    principal = charger_config(env={}).moteurs.llm.principal
    with pytest.raises(ValueError, match="D-BNF9"):
        ClientOllama(url, principal)


def test_aucune_adresse_internet_dans_le_code(racine):
    fichiers = [p for dossier in ("commun", "afifa", "afif") if (racine / dossier).is_dir()
                for p in (racine / dossier).rglob("*.py")]
    trouves = [(f.relative_to(racine), hote) for f in fichiers
               for hote in ADRESSE.findall(f.read_text(encoding="utf-8")) if hote not in HOTES_PERMIS]
    assert trouves == []
