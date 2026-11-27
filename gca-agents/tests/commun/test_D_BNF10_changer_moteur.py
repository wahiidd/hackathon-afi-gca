"""D-BNF10 : moteurs de dialecte et de voix interchangeables par configuration (et D-UC16 : l'administrateur
choisit moteurs et langues actives sans modifier le code).

Critère du cahier [01] (BNF10) : « Changement sans modifier le code ».
"""
import shutil

import pytest
import yaml

from commun.config import ConfigInvalide, charger_config

LANGUES_DU_CAHIER = {"tn", "fr", "en", "ar", "dz", "ly", "de", "tr"}   # [01] IV.3


def _copier_config(tmp_path, racine):
    dossier = tmp_path / "config"
    shutil.copytree(racine / "config", dossier)
    return dossier


def _modifier(dossier, fichier, modification):
    chemin = dossier / fichier
    donnees = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    modification(donnees)
    chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True), encoding="utf-8")


def test_la_configuration_livree_est_valide(racine):
    cfg = charger_config(racine / "config", env={})
    assert cfg.moteurs.llm.principal.modele
    assert cfg.moteurs.llm.secours.modele
    assert cfg.moteurs.llm.principal.reflexion is False          # décision Q20
    assert {l.code for l in cfg.langues.langues} == LANGUES_DU_CAHIER
    assert set(cfg.afif.langues) == {"ar", "fr", "tn"}          # A-BF01


def test_changer_le_llm_et_une_voix_par_la_configuration(tmp_path, racine):
    dossier = _copier_config(tmp_path, racine)

    def changer(d):
        d["llm"]["principal"]["modele"] = "modele-de-test:1b"
        d["synthese"]["voix"]["fr"] = "fr_FR-voix-de-test"
    _modifier(dossier, "moteurs.yaml", changer)

    cfg = charger_config(dossier, env={})
    assert cfg.moteurs.llm.principal.modele == "modele-de-test:1b"
    assert cfg.moteurs.synthese.voix["fr"] == "fr_FR-voix-de-test"


def test_changer_le_moteur_de_reconnaissance_d_une_langue(tmp_path, racine):
    dossier = _copier_config(tmp_path, racine)
    _modifier(dossier, "moteurs.yaml",
              lambda d: d["reconnaissance"]["par_langue"].update({"tn": {"moteur": "whisper_cpp", "modele": "autre"}}))

    cfg = charger_config(dossier, env={})
    assert cfg.moteurs.moteur_reconnaissance("tn").moteur == "whisper_cpp"
    assert cfg.moteurs.moteur_reconnaissance("de") == cfg.moteurs.reconnaissance.defaut


def test_le_dossier_de_config_se_choisit_par_variable_d_environnement(tmp_path, racine):
    dossier = _copier_config(tmp_path, racine)
    _modifier(dossier, "moteurs.yaml", lambda d: d["embeddings"].update({"modele": "autre-embedding"}))

    cfg = charger_config(env={"GCA_CONFIG_DIR": str(dossier)})
    assert cfg.moteurs.embeddings.modele == "autre-embedding"


def test_un_moteur_inconnu_est_refuse_avec_le_nom_du_fichier(tmp_path, racine):
    dossier = _copier_config(tmp_path, racine)
    _modifier(dossier, "moteurs.yaml", lambda d: d["synthese"].update({"moteur": "moteur-qui-n-existe-pas"}))
    with pytest.raises(ConfigInvalide, match="moteurs.yaml"):
        charger_config(dossier, env={})


def test_une_langue_du_cahier_ne_peut_pas_manquer(tmp_path, racine):
    dossier = _copier_config(tmp_path, racine)
    _modifier(dossier, "langues.yaml", lambda d: d.update({"langues": [l for l in d["langues"] if l["code"] != "tr"]}))
    with pytest.raises(ConfigInvalide, match="tr"):
        charger_config(dossier, env={})


def test_une_langue_sans_voix_doit_avoir_un_repli_annonce(tmp_path, racine):
    """D-BF8 : pour un dialecte sans voix adaptée, on lit en arabe en le signalant."""
    dossier = _copier_config(tmp_path, racine)
    _modifier(dossier, "moteurs.yaml", lambda d: d["synthese"]["repli"].pop("tn"))
    with pytest.raises(ConfigInvalide, match="tn"):
        charger_config(dossier, env={})


def test_les_poids_du_score_font_100(tmp_path, racine):
    dossier = _copier_config(tmp_path, racine)
    _modifier(dossier, "score.yaml", lambda d: d["criteres"]["prix"].update({"points": 50}))
    with pytest.raises(ConfigInvalide, match="100"):
        charger_config(dossier, env={})


def test_aucun_nom_de_modele_dans_le_code(racine):
    """Le nom d'un modèle n'apparaît que dans config/ : le changer ne touche jamais au code."""
    noms = charger_config(racine / "config", env={}).moteurs.noms_de_modeles()
    assert noms, "la configuration doit nommer au moins un modèle"
    fichiers = [p for dossier in ("commun", "afifa", "afif", "outils") if (racine / dossier).is_dir()
                for p in (racine / dossier).rglob("*.py")]
    trouves = [(f.relative_to(racine), nom) for f in fichiers
               for nom in noms if nom in f.read_text(encoding="utf-8")]
    assert trouves == [], f"noms de modèles écrits dans le code : {trouves}"
