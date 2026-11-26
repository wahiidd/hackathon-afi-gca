"""D-BNF11 : un service Python à part est accepté s'il expose une API HTTP ; démarrage documenté.
D-LIV1 : dépôt avec un fichier d'installation, sans clé ni donnée personnelle.

Critère du cahier [01] (BNF11) : « Démarrage documenté ».
"""
import tomllib


def test_readme_et_install_existent_et_se_citent(racine):
    readme = (racine / "README.md").read_text(encoding="utf-8")
    assert (racine / "INSTALL.md").is_file()
    assert "INSTALL.md" in readme


def test_install_couvre_mac_et_windows(racine):
    texte = (racine / "INSTALL.md").read_text(encoding="utf-8")
    for attendu in ("## Mac", "## Windows", "3.12", ".env.example", "pip install", "pytest", "verifier_machine",
                    "127.0.0.1:8800"):
        assert attendu in texte, f"INSTALL.md doit parler de « {attendu} »"


def test_pyproject_demande_python_3_12(racine):
    projet = tomllib.loads((racine / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert projet["requires-python"].startswith(">=3.12")
    dependances = " ".join(projet["dependencies"])
    assert "pydantic" in dependances and "pyyaml" in dependances.lower()
