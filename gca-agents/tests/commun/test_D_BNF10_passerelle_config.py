"""D-BNF10 : le LLM se change par la configuration, sans toucher au code ; la passerelle envoie exactement les
réglages de config/moteurs.yaml (modèle, réflexion coupée, échantillonnage recommandé par Qwen : décision Q20).
"""
import shutil

import pytest
import yaml

from commun.config import ConfigInvalide, charger_config
from commun.llm.factice import OllamaFactice, panne, texte
from commun.llm.passerelle import Passerelle

MESSAGES = [{"role": "user", "content": "Bonjour"}]


def _config_modifiee(tmp_path, racine, modification):
    dossier = tmp_path / "config"
    shutil.copytree(racine / "config", dossier)
    f = dossier / "moteurs.yaml"
    donnees = yaml.safe_load(f.read_text(encoding="utf-8"))
    modification(donnees)
    f.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")
    return charger_config(dossier, env={})


def test_la_requete_porte_les_reglages_de_la_configuration(racine):
    moteurs = charger_config(env={}).moteurs
    principal = moteurs.llm.principal
    faux = OllamaFactice({principal.modele: [texte("Bonjour.")]})
    Passerelle(moteurs, transport=faux.transport()).generer("redaction", MESSAGES, langue="fr")

    requete = faux.requetes[0]
    assert requete["model"] == principal.modele
    assert requete["think"] is False and requete["stream"] is False
    assert requete["options"] == {"temperature": principal.temperature, "top_p": principal.top_p,
                                  "top_k": principal.top_k, "min_p": principal.min_p,
                                  "presence_penalty": principal.presence_penalty,
                                  "num_predict": principal.max_jetons, "num_ctx": principal.contexte}
    assert requete["keep_alive"] == moteurs.llm.keep_alive


def test_changer_les_modeles_dans_la_configuration_suffit(tmp_path, racine):
    def changer(d):
        d["llm"]["principal"]["modele"] = "modele-a:1b"
        d["llm"]["secours"]["modele"] = "modele-b:1b"
    moteurs = _config_modifiee(tmp_path, racine, changer).moteurs
    faux = OllamaFactice({"modele-a:1b": [panne()], "modele-b:1b": [texte("ok")]})
    Passerelle(moteurs, transport=faux.transport()).generer("redaction", MESSAGES, langue="fr")
    assert faux.modeles_appeles() == ["modele-a:1b", "modele-b:1b"]


def test_reactiver_la_reflexion_par_la_configuration(tmp_path, racine):
    """Repli prévu par la réserve R16 : la réflexion se réactive sans code."""
    moteurs = _config_modifiee(tmp_path, racine, lambda d: d["llm"]["principal"].update({"reflexion": True})).moteurs
    faux = OllamaFactice({moteurs.llm.principal.modele: [texte("ok")]})
    Passerelle(moteurs, transport=faux.transport()).generer("redaction", MESSAGES, langue="fr")
    assert faux.requetes[0]["think"] is True


def test_un_fournisseur_de_llm_inconnu_est_refuse(tmp_path, racine):
    with pytest.raises(ConfigInvalide, match="moteurs.yaml"):
        _config_modifiee(tmp_path, racine, lambda d: d["llm"].update({"fournisseur": "service-en-ligne"}))


def test_le_budget_total_ne_depasse_pas_35_s(racine):
    """D-BNF2 : 35 s au plus pour une réponse écrite ; la passerelle en garde une part pour le reste du graphe."""
    assert charger_config(env={}).moteurs.llm.budget_s < 35


def test_la_longueur_et_les_repetitions_sont_bornees_par_la_configuration():
    """Essai réel (27/11) : sans plafond, le modèle peut boucler jusqu'au délai et faire tomber tout le tour."""
    moteurs = charger_config(env={}).moteurs
    faux = OllamaFactice({moteurs.llm.principal.modele: [texte("Bonjour")]})
    Passerelle(moteurs, transport=faux.transport()).generer("test", [{"role": "user", "content": "Bonjour"}])
    options = faux.requetes[0]["options"]
    r = moteurs.llm.principal
    assert options["num_predict"] == r.max_jetons and options["presence_penalty"] == r.presence_penalty
    assert options["num_ctx"] == r.contexte


def test_une_reponse_coupee_au_plafond_est_invalide():
    from commun.llm.factice import coupee
    moteurs = charger_config(env={}).moteurs
    faux = OllamaFactice({moteurs.llm.principal.modele: [coupee("Le m² coûte 3 3 3 3")],
                          moteurs.llm.secours.modele: [texte("Bonjour")]})
    sortie = Passerelle(moteurs, transport=faux.transport()).generer("test", [{"role": "user", "content": "x"}])
    assert sortie.source == "llm_secours" and sortie.texte == "Bonjour"
    assert any("coupée" in (e.erreur or "") for e in sortie.essais)
