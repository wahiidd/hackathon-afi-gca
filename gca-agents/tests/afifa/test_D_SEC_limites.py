"""D-SEC (VI.4) : limite du nombre de requêtes (déni de service, essais de mot de passe).

- Chat : au plus N messages par minute et par conversation, et M pour tout le poste (Ollama est partagé). Au-delà :
  HTTP 429, l'en-tête Retry-After, et rien n'est envoyé au modèle.
- Back-office : au-delà de K mots de passe faux par minute et par adresse, HTTP 429, même avec le bon mot de passe.
Réglages : config/afifa.yaml, `limites`.
"""
from fastapi.testclient import TestClient

from afifa.api import creer_app
from afifa.communication.limites import Limiteur
from afifa.graphe.pipeline import Afifa
from commun.config import charger_config
from commun.llm.factice import texte
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme
from tests.afifa.conftest import PRINCIPAL


class Horloge:
    def __init__(self):
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


def test_le_limiteur_compte_sur_une_minute_glissante():
    h = Horloge()
    lim = Limiteur(3, 60, horloge=h)
    assert [lim.essayer("a") for _ in range(3)] == [0, 0, 0]
    assert lim.essayer("a") == 60                                   # 4e requête : attendre la fin de la minute
    assert lim.essayer("b") == 0                                    # une autre conversation n'est pas gênée
    h.t += 30
    assert lim.essayer("a") == 30                                   # refusée, et non comptée
    h.t += 31
    assert lim.essayer("a") == 0                                    # la fenêtre a glissé


def test_zero_veut_dire_pas_de_limite():
    lim = Limiteur(0)
    assert all(lim.essayer("a") == 0 for _ in range(1000))


def _client(fabriquer, **limites):
    afifa, faux = fabriquer({PRINCIPAL: [texte("Bonjour, que puis-je faire pour vous ?")] * 50})
    config = afifa.config.model_copy(update={"afifa": afifa.config.afifa.model_copy(update={
        "limites": afifa.config.afifa.limites.model_copy(update=limites)})})
    afifa.config = config
    return TestClient(creer_app(afifa)), faux


def test_au_dela_de_la_limite_par_conversation_le_chat_repond_429_sans_appeler_le_modele(fabriquer):
    client, faux = _client(fabriquer, messages_par_minute_conversation=3, messages_par_minute_total=100)
    corps = {"message": "Je cherche une usine à Sousse", "session_id": "visiteur-1"}
    assert [client.post("/afifa/chat", json=corps).status_code for _ in range(3)] == [200, 200, 200]
    appels = len(faux.requetes)
    r = client.post("/afifa/chat", json=corps)
    assert r.status_code == 429 and int(r.headers["Retry-After"]) > 0
    assert "réessayez dans" in r.json()["detail"]
    assert len(faux.requetes) == appels                               # rien n'est parti au modèle
    assert client.post("/carte/chatbot", json={**corps, "session_id": "visiteur-2"}).status_code == 200


def test_la_limite_du_poste_protege_ollama_meme_avec_des_conversations_differentes(fabriquer):
    client, _ = _client(fabriquer, messages_par_minute_conversation=100, messages_par_minute_total=4)
    codes = [client.post("/afifa/chat", json={"message": "Bonjour", "session_id": f"s-{i}"}).status_code
             for i in range(6)]
    assert codes == [200, 200, 200, 200, 429, 429]


def test_le_back_office_bloque_apres_trop_de_mots_de_passe_faux(vocabulaire):
    config = charger_config(env={"AFIFA_ADMIN_PASSWORD": "change-me-essai"})
    config = config.model_copy(update={"afifa": config.afifa.model_copy(update={
        "limites": config.afifa.limites.model_copy(update={"essais_admin_par_minute": 3})})})
    afifa = Afifa(config=config, passerelle=Passerelle(config.moteurs),
                  plateforme=ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=5), vocabulaire=vocabulaire)
    client = TestClient(creer_app(afifa))
    faux = {"Authorization": "Bearer mauvais"}
    bon = {"Authorization": "Bearer change-me-essai"}
    assert client.get("/afifa/admin/apprentissage", headers=bon).status_code == 200      # le bon passe
    assert [client.get("/afifa/admin/apprentissage", headers=faux).status_code for _ in range(3)] == [401] * 3
    r = client.get("/afifa/admin/apprentissage", headers=bon)
    assert r.status_code == 429 and int(r.headers["Retry-After"]) > 0                  # même le bon attend


def test_les_limites_sont_dans_la_configuration():
    limites = charger_config(env={}).afifa.limites
    assert limites.messages_par_minute_conversation == 12
    assert limites.messages_par_minute_total == 60
    assert limites.essais_admin_par_minute == 5
