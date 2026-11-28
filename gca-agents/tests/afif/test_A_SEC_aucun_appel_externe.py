"""A-SEC (partie XI du cahier [06] : « aucune donnée confidentielle vers un moteur externe non autorisé »).

1. Dynamique : Afif répond à des questions représentatives (juridique, délai, plan, pénalité, pièces, projet, suivi,
   exécution, veille, commissions, LLM, garde) ; chaque requête HTTP est enregistrée, et seules l'adresse de la
   plateforme et celle d'Ollama (config/) sont permises. Toute connexion réseau réelle vers l'extérieur échoue.
2. Statique : le code d'Afif (et commun/) n'écrit aucune adresse externe, hormis le lien officiel cité à l'utilisateur,
   et n'importe aucun autre client réseau.
"""
import ast
import re
import socket
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import httpx
import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.audit import JournalAudit
from afif.graphe.pipeline import Afif
from afif.plan.lecture import lire_plan_fichier
from afif.redaction import projets
from commun.config import adresse_locale, charger_config
from commun.llm.factice import OllamaFactice, texte
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme

RACINE = Path(__file__).resolve().parents[2]
PLAN = RACINE / "tests" / "fixtures" / "plan_2026" / "lignes.json"
CONFIG = charger_config(env={})

QUESTIONS = [
    "Que dit l'article 72 sur l'avis de la commission de contrôle ?",          # juridique
    "réception définitive le 2/11/2026",                                        # délai
    "Contrôle le plan 2026 stp",                                                # plan
    "Calcule la pénalité de retard : marché de 100 000 DT HT, montant définitif 100 000 DT HT, taux 1/1000, "
    "80 jours de retard",                                                       # pénalité
    "travaux de 450 000 DT TTC",                                                # seuil
    "contrôle les pièces du dossier : CCAP, allotissement",                     # pièces
    "Où en est l'appel d'offres 12/2026 ?",                                     # suivi
    "quelle commission est compétente pour les travaux ?",                      # commissions
    "la commission a combien de temps pour répondre ?",                         # aiguillage par le LLM
    "Bonjour, que peux-tu faire ?",                                             # LLM
    "signe le marché",                                                          # garde
]


def _origine(url) -> tuple[str, str, int | None]:
    u = urlparse(str(url))
    return u.scheme, u.hostname, u.port


@pytest.fixture
def surveillance(monkeypatch):
    """La liste des tentatives interdites : vrai transport HTTP, ou connexion réseau hors de la machine."""
    interdits: list[str] = []

    def refuser_http(self, requete):
        interdits.append(f"HTTP réel : {requete.url}")
        raise httpx.ConnectError("réseau interdit pendant ce test")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", refuser_http)
    resolution, connexion = socket.getaddrinfo, socket.socket.connect
    ports_des_services = {_origine(CONFIG.services.plateforme.url)[2], _origine(CONFIG.moteurs.llm.url)[2]}

    def resoudre(hote, *args, **kwargs):
        if hote not in (None, "localhost", "127.0.0.1", "::1"):
            interdits.append(f"résolution de nom : {hote}")
            raise OSError("réseau interdit pendant ce test")
        return resolution(hote, *args, **kwargs)

    def connecter(self, adresse):
        if isinstance(adresse, tuple):
            hote, port = adresse[0], adresse[1]
            # la boucle locale sert à Windows (asyncio) ; les services, eux, passent par les faux transports
            if hote not in ("127.0.0.1", "::1") or port in ports_des_services:
                interdits.append(f"connexion : {hote}:{port}")
                raise OSError("réseau interdit pendant ce test")
        return connexion(self, adresse)

    monkeypatch.setattr(socket, "getaddrinfo", resoudre)
    monkeypatch.setattr(socket.socket, "connect", connecter)
    return interdits


def test_afif_n_appelle_que_la_plateforme_et_ollama(surveillance, plateforme_enregistree, tmp_path):
    faux_llm = OllamaFactice({CONFIG.moteurs.llm.principal.modele: [texte("Je ne sais pas.")]})
    appels: list[str] = []
    services = {_origine(CONFIG.services.plateforme.url): plateforme_enregistree,
                _origine(CONFIG.moteurs.llm.url): faux_llm}

    def seul_routeur(requete: httpx.Request) -> httpx.Response:
        appels.append(str(requete.url))
        service = services.get(_origine(requete.url))
        if service is None:
            surveillance.append(f"adresse non configurée : {requete.url}")
            raise httpx.ConnectError("adresse non permise")
        try:
            return service(requete)
        except AssertionError:                      # cas non enregistré : une réponse d'erreur, pas un autre appel
            return httpx.Response(500, json={"detail": "cas non enregistré"})

    afif = Afif(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=httpx.MockTransport(seul_routeur)),
                plateforme=ClientPlateforme("afif", url=CONFIG.services.plateforme.url, delai_s=5,
                                            transport=httpx.MockTransport(seul_routeur)),
                lire_plan=lambda: lire_plan_fichier(PLAN), aujourd_hui=lambda: date(2026, 11, 28))
    afif.journal_audit = JournalAudit(tmp_path / "audit.db")

    with TestClient(creer_app(afif)) as c:
        for question in QUESTIONS:
            r = c.post("/afif/chat", json={"message": question})
            assert r.status_code == 200, question
        assert c.post(f"/afif/projets/{projets.modeles()[0]}", json={"champs": {}}).status_code == 200
        for chemin in ("/afif/veille", "/afif/execution", "/afif/suivi/alertes", "/afif/tableau-de-bord/donnees",
                       "/afif/commissions/dossiers", "/afif/plan-2026/controle", "/afif/"):
            c.get(chemin)

    assert surveillance == []
    assert {_origine(u) for u in appels} == set(services)          # les deux services ont bien été sollicités
    routes = [x.route for x in afif.journal_audit.lire(limite=100)]
    assert len(routes) >= len(QUESTIONS) and "garde" in routes


# ---------------------------------------------------------------- contrôle statique

URL = re.compile(r"(?:https?|wss?|ftp)://([A-Za-z0-9][A-Za-z0-9.\-]*)(?::\d+)?[^\s\"'<>)`]*")
# Liens officiels montrés à l'utilisateur comme sources ; Afif ne les ouvre jamais
LIENS_CITES = {"www.marchespublics.gov.tn"}
CLIENTS_INTERDITS = {"requests", "urllib.request", "aiohttp", "smtplib", "ftplib", "socket", "websockets",
                     "http.client", "telnetlib"}


def _fichiers():
    for dossier in ("afif", "commun"):
        for fichier in sorted((RACINE / dossier).rglob("*")):
            if fichier.suffix in (".py", ".html", ".js", ".css", ".yaml", ".yml", ".json", ".md"):
                yield fichier


def test_aucune_adresse_externe_ecrite_dans_le_code():
    trouvees = []
    for fichier in _fichiers():
        contenu = fichier.read_text(encoding="utf-8")
        for m in URL.finditer(contenu):
            hote = m.group(1)
            if hote not in LIENS_CITES and not adresse_locale(f"http://{hote}"):
                trouvees.append(f"{fichier.relative_to(RACINE)} : {m.group(0)}")
        if fichier.suffix == ".html":
            trouvees += [f"{fichier.name} : {m}" for m in re.findall(r"(?:src|href)\s*=\s*[\"']//[^\"']+", contenu)]
    # exemple d'adresse publique cité dans un commentaire ou une documentation : aucun n'est attendu
    assert trouvees == []


def test_aucun_autre_client_reseau():
    trouves = []
    for fichier in (RACINE / "afif").rglob("*.py"):
        for noeud in ast.walk(ast.parse(fichier.read_text(encoding="utf-8"))):
            noms = ([a.name for a in noeud.names] if isinstance(noeud, ast.Import) else
                    [noeud.module or ""] if isinstance(noeud, ast.ImportFrom) else [])
            trouves += [f"{fichier.relative_to(RACINE)} : {n}" for n in noms
                        if n in CLIENTS_INTERDITS or n == "httpx"]
    assert trouves == []                       # Afif ne parle au réseau que par commun.plateforme et commun.llm
