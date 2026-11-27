"""D-BNF9 : clés d'API hors du code, aucune donnée personnelle ni brute dans le dépôt.

Critère du cahier [01] (BNF9) : « Aucune clé dans le dépôt ».
Règle 8 de CLAUDE.md : pas de .env, afi.sql, PDF, xlsx, docx, ni de base de données dans Git.

Les « fausses clés » de ces tests sont assemblées à l'exécution, pour que ce fichier
ne contienne lui-même aucune chaîne qui ressemble à une clé.
"""
import shutil
import subprocess

import pytest

from outils.verifier_depot import verifier_depot


def test_le_depot_ne_contient_ni_cle_ni_fichier_interdit(racine):
    problemes = verifier_depot(racine)
    assert problemes == [], "\n".join(str(p) for p in problemes)


def test_le_verificateur_trouve_une_cle_plantee(tmp_path):
    fausses_cles = {
        "openai.py": 'CLE = "' + "sk-" + "a1B2c3D4" * 4 + '"\n',
        "google.py": "cle = '" + "AIza" + "Sy" + "x" * 33 + "'\n",
        "github.txt": "jeton " + "ghp_" + "Z9" * 18 + "\n",
        "aws.cfg": "id = " + "AKIA" + "ABCDEFGHIJKLMNOP" + "\n",
        "cle.txt": "-----BEGIN " + "RSA PRIVATE KEY-----\nabc\n",
        "reglage.yaml": "pass" + "word: '" + "Tr3s-s3cret!" + "'\n",
        "base.py": 'URL = "postgresql://afi_admin:' + "VraiMotDePasse42" + '@localhost:5433/afi"\n',
    }
    for nom, contenu in fausses_cles.items():
        (tmp_path / nom).write_text(contenu, encoding="utf-8")

    problemes = verifier_depot(tmp_path)

    trouves = {p.chemin.name for p in problemes}
    assert trouves == set(fausses_cles), f"non détectés : {set(fausses_cles) - trouves}"


def test_le_verificateur_ignore_les_valeurs_factices(tmp_path):
    (tmp_path / ".env.example").write_text(
        "AFIFA_RO_PASSWORD=change-me-afifa\nAFIF_RO_PASSWORD=\nADMIN_TOKEN=<a-remplir>\n", encoding="utf-8"
    )
    (tmp_path / "reglage.yaml").write_text("mot_de_passe: ''\nurl: postgresql://afi_admin:change-me-local@localhost/afi\n",
                                           encoding="utf-8")
    assert verifier_depot(tmp_path) == []


def test_le_verificateur_trouve_les_fichiers_interdits(tmp_path):
    interdits = [".env", "afi.sql", "cahier.pdf", "plan.xlsx", "note.docx", "base.db", "question.wav",
                 "modele.gguf", "carte.pmtiles"]
    for nom in interdits:
        (tmp_path / nom).write_bytes(b"x")
    (tmp_path / ".env.example").write_text("AFIFA_RO_PASSWORD=\n", encoding="utf-8")

    trouves = {p.chemin.name for p in verifier_depot(tmp_path)}

    assert trouves == set(interdits)


def test_env_example_ne_contient_que_des_valeurs_factices(racine):
    exemple = racine / ".env.example"
    assert exemple.is_file(), ".env.example doit exister (modèle du .env, sans vraie valeur)"
    problemes = verifier_depot(racine)
    assert not [p for p in problemes if p.chemin.name == ".env.example"]


@pytest.mark.skipif(shutil.which("git") is None, reason="git absent")
@pytest.mark.parametrize("chemin", [
    ".env", ".env.local", "var/afifa.db", "afi.sql", "cahier.pdf", "plan.xlsx", "note.docx", "ancien.doc",
    "base.sqlite", "audio.wav", "voix.webm", "modele.gguf", "carte.pmtiles", ".venv/lib/x.py",
    "commun/__pycache__/x.pyc",
])
def test_gitignore_bloque_les_fichiers_interdits(racine, chemin):
    resultat = subprocess.run(["git", "check-ignore", "-q", "--no-index", chemin], cwd=racine)
    assert resultat.returncode == 0, f"{chemin} n'est pas ignoré par .gitignore"


@pytest.mark.skipif(shutil.which("git") is None, reason="git absent")
def test_gitignore_garde_le_modele_env_example(racine):
    resultat = subprocess.run(["git", "check-ignore", "-q", "--no-index", ".env.example"], cwd=racine)
    assert resultat.returncode == 1, ".env.example doit rester dans Git"


@pytest.mark.skipif(shutil.which("git") is None, reason="git absent")
def test_dans_un_sous_dossier_d_un_depot_les_fichiers_ignores_ne_comptent_pas(tmp_path):
    """Dépôt unique (27/11/2026) : gca-agents/ est un sous-dossier ; son .git est à la racine du dépôt. Un .env
    ou un PDF ignoré par Git ne doit pas être signalé, mais un PDF que Git suivrait, si."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_text(".env\nignore.pdf\n", encoding="utf-8")
    sous = tmp_path / "gca-agents"
    sous.mkdir()
    (sous / ".env").write_text("AFIFA_RO_PASSWORD=" + "VraiMotDePasse42" + "\n", encoding="utf-8")
    (sous / "ignore.pdf").write_bytes(b"%PDF")
    assert verifier_depot(sous) == []
    (sous / "suivi.pdf").write_bytes(b"%PDF")
    assert [p.chemin.name for p in verifier_depot(sous)] == ["suivi.pdf"]
