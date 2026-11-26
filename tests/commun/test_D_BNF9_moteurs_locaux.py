"""D-BNF9 : aucune donnée envoyée à un service externe ; tout tourne en local (CLAUDE.md, contrainte n° 1).

La configuration refuse toute adresse de moteur ou de plateforme qui n'est pas locale :
la machine elle-même, un réseau privé (partage de connexion de l'équipe, Q3) ou un nom en .local.
"""
import shutil

import pytest
import yaml

from commun.config import ConfigInvalide, charger_config


def _config_avec(tmp_path, racine, url_llm=None, url_plateforme=None):
    dossier = tmp_path / "config"
    shutil.copytree(racine / "config", dossier)
    if url_llm:
        f = dossier / "moteurs.yaml"
        donnees = yaml.safe_load(f.read_text(encoding="utf-8"))
        donnees["llm"]["url"] = url_llm
        f.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")
    if url_plateforme:
        f = dossier / "services.yaml"
        donnees = yaml.safe_load(f.read_text(encoding="utf-8"))
        donnees["plateforme"]["url"] = url_plateforme
        f.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")
    return dossier


@pytest.mark.parametrize("url", [
    "https://api.openai.com/v1",
    "https://generativelanguage.googleapis.com",
    "https://api.anthropic.com",
    "http://8.8.8.8:11434",
])
def test_un_llm_externe_est_refuse(tmp_path, racine, url):
    dossier = _config_avec(tmp_path, racine, url_llm=url)
    with pytest.raises(ConfigInvalide, match="D-BNF9"):
        charger_config(dossier, env={})


@pytest.mark.parametrize("url", [
    "http://127.0.0.1:11434",
    "http://localhost:11434",
    "http://172.20.10.2:11434",   # partage de connexion d'un téléphone (Q3)
    "http://192.168.1.20:11434",
    "http://10.0.0.5:11434",
    "http://mac-gca.local:11434",
])
def test_un_llm_local_ou_du_reseau_prive_est_accepte(tmp_path, racine, url):
    dossier = _config_avec(tmp_path, racine, url_llm=url)
    assert charger_config(dossier, env={}).moteurs.llm.url == url


def test_ollama_url_dans_l_environnement_remplace_la_config(racine):
    cfg = charger_config(racine / "config", env={"OLLAMA_URL": "http://172.20.10.2:11434"})
    assert cfg.moteurs.llm.url == "http://172.20.10.2:11434"


def test_ollama_url_externe_dans_l_environnement_est_refusee(racine):
    with pytest.raises(ConfigInvalide, match="D-BNF9"):
        charger_config(racine / "config", env={"OLLAMA_URL": "https://ollama.example.com"})


def test_une_plateforme_externe_est_refusee(tmp_path, racine):
    dossier = _config_avec(tmp_path, racine, url_plateforme="https://donnees.example.com")
    with pytest.raises(ConfigInvalide, match="D-BNF9"):
        charger_config(dossier, env={})


def test_les_mots_de_passe_ne_s_affichent_jamais(racine):
    valeur_test = "valeur-" + "de-test-123"
    cfg = charger_config(racine / "config", env={"AFIFA_RO_PASSWORD": valeur_test})
    assert cfg.secrets.afifa_ro_password.get_secret_value() == valeur_test
    assert valeur_test not in repr(cfg)
    assert valeur_test not in str(cfg)
    assert valeur_test not in cfg.model_dump_json()


def test_le_fichier_env_est_lu(tmp_path, racine):
    fichier_env = tmp_path / ".env"
    fichier_env.write_text("# commentaire\nAFIF_RO_PASS" + "WORD = 'depuis-le-fichier'\n", encoding="utf-8")
    cfg = charger_config(racine / "config", fichier_env=fichier_env)
    assert cfg.secrets.afif_ro_password.get_secret_value() == "depuis-le-fichier"
