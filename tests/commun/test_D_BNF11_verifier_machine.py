"""D-BNF11 (démarrage documenté) : outils/verifier_machine.py dit ce qui manque sur un poste et comment le corriger.

Il ne plante jamais : une plateforme ou un Ollama absents donnent un avertissement avec la correction.
"""
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from outils import verifier_machine as vm

INJOIGNABLE = "http://127.0.0.1:9"   # port 9 : rien n'y écoute


@pytest.fixture
def faux_ollama():
    """Un petit serveur HTTP local qui répond comme Ollama à /api/tags."""
    class Gestionnaire(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 (nom imposé par http.server)
            corps = json.dumps({"models": [{"name": "modele-a:8b"}, {"name": "embed-b:latest"}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(corps)

        def log_message(self, *args):
            pass

    serveur = HTTPServer(("127.0.0.1", 0), Gestionnaire)
    fil = threading.Thread(target=serveur.serve_forever, daemon=True)
    fil.start()
    yield f"http://127.0.0.1:{serveur.server_address[1]}"
    serveur.shutdown()


@pytest.mark.parametrize("version, niveau", [((3, 11, 9), "ERREUR"), ((3, 12, 4), "OK"), ((3, 13, 1), "AVERT")])
def test_version_de_python(version, niveau):
    assert vm.verifier_python(version).niveau == niveau


@pytest.mark.parametrize("go, attendu", [(24, "m-principal"), (16, "m-secours"), (8, "factice")])
def test_conseil_selon_la_memoire(go, attendu):
    """Décision Q3 : le modèle de secours en local seulement à partir de 16 Go ; sinon LLM factice et Ollama du Mac.
    Les noms des modèles viennent de la configuration (D-BNF10), d'où les noms factices ici."""
    resultat = vm.verifier_memoire(go, principal="m-principal", secours="m-secours")
    assert attendu in resultat.detail


def test_ollama_injoignable_donne_un_avertissement_et_la_correction():
    resultat = vm.verifier_ollama(INJOIGNABLE, ["modele-a:8b"])
    assert resultat.niveau == "AVERT"
    assert resultat.correction


def test_ollama_signale_les_modeles_manquants(faux_ollama):
    resultat = vm.verifier_ollama(faux_ollama, ["modele-a:8b", "embed-b", "absent:4b"])
    assert resultat.niveau == "AVERT"
    assert "absent:4b" in resultat.detail
    assert "ollama pull absent:4b" in resultat.correction


def test_ollama_complet(faux_ollama):
    assert vm.verifier_ollama(faux_ollama, ["modele-a:8b", "embed-b"]).niveau == "OK"


def test_plateforme_injoignable_donne_un_avertissement():
    resultats = vm.verifier_plateforme(INJOIGNABLE)
    assert resultats[0].niveau == "AVERT"
    assert "docker" in resultats[0].correction


def test_le_script_s_execute_et_affiche_l_etat(racine):
    sortie = subprocess.run([sys.executable, str(racine / "outils" / "verifier_machine.py")], cwd=racine,
                            capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert sortie.returncode in (0, 1), sortie.stderr
    for sujet in ("Python", "Mémoire", "Disque", "Configuration", "Ollama", "Plateforme"):
        assert sujet in sortie.stdout
