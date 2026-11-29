"""D-BNF4 : panne d'un moteur (LLM, plateforme, voix) : réponse en texte quand même (critère : aucun message d'erreur brut).

Pires cas, tous ensemble : le modèle principal ET le modèle de secours en panne, la plateforme injoignable (connexion
refusée) ou en erreur interne (HTTP 500). Pour chaque demande (salutation, refus, recherche, budget, tableau, graphique,
fiche, dialecte, arabe), Afifa répond poliment en texte, dans la langue du visiteur, sans trace technique, et oriente
vers l'AFI quand elle n'a pas de données. La voix est un service à part : sa panne ne touche pas le texte (le champ
`voix` n'est qu'une préparation du texte, faite par le code).
"""
import re

import httpx
import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.graphe.pipeline import Afifa
from commun.llm.factice import OllamaFactice, panne
from commun.llm.passerelle import Passerelle
from commun.plateforme import ClientPlateforme
from tests.afifa.conftest import CONFIG, PRINCIPAL, SECOURS

ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")
BRUT = re.compile(r"Traceback|Exception|Error\b|ConnectError|HTTP ?[45]\d\d|\b(?:None|null|undefined|NaN)\b|"
                  r"\{[FZ]\d+\}|status_code|stack|\bjson\b|127\.0\.0\.1|localhost", re.IGNORECASE)
DEMANDES = [("Salut, ça va ?", False), ("C'est quoi le bitcoin ?", False), ("Je cherche un terrain à Sfax", False),
            ("Combien coûterait 3000 m² ?", True), ("J'ai un budget de 100 000 DT pour 3000 m²", True),
            ("Mets-les dans un tableau", True), ("Génère un graphique des prix des zones de Sousse", False),
            ("Comment acheter un lot à l'AFI ?", False), ("n7eb terrain f Sousse", False),
            ("أبحث عن أرض في صفاقس", False), ("I need land near Bizerte", False)]


def _plateforme(gestion) -> ClientPlateforme:
    return ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=1, transport=httpx.MockTransport(gestion))


def _refusee(requete):
    raise httpx.ConnectError("connexion refusée", request=requete)


def _erreur_500(requete):
    return httpx.Response(500, text="Internal Server Error")


@pytest.mark.parametrize("gestion", [_refusee, _erreur_500], ids=["plateforme-injoignable", "plateforme-500"])
@pytest.mark.parametrize("message, contexte", DEMANDES, ids=[m[:30] for m, _ in DEMANDES])
def test_tout_en_panne_reponse_en_texte_sans_erreur_brute(vocabulaire, gestion, message, contexte):
    faux = OllamaFactice({PRINCIPAL: [panne()], SECOURS: [panne()]})
    afifa = Afifa(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=faux.transport()),
                  plateforme=_plateforme(gestion), vocabulaire=vocabulaire)
    historique = [MessageHistorique(role="assistant", content=ZONES)] if contexte else []
    r = afifa.repondre(RequeteChat(message=message, history=historique))
    assert r.message.strip() and not BRUT.search(r.message), r.message
    assert r.verification.ok
    assert r.voix and r.voix["texte"] and not BRUT.search(r.voix["texte"])   # le texte à lire existe aussi
    if r.intention not in ("conversation",) and "[[ZONE:" not in r.message and "?" not in r.message:
        assert "Agence Foncière Industrielle" in r.message                  # D-BF6 : orienté vers l'AFI


def test_un_tableau_sans_plateforme_dit_que_les_donnees_ne_sont_pas_joignables(vocabulaire):
    """Les zones sont dans la conversation mais la plateforme ne répond pas : on ne redemande pas au visiteur ce qu'il
    cherche, on dit qu'on ne peut pas répondre maintenant et on donne le contact de l'AFI."""
    faux = OllamaFactice({PRINCIPAL: [panne()], SECOURS: [panne()]})
    afifa = Afifa(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=faux.transport()),
                  plateforme=_plateforme(_refusee), vocabulaire=vocabulaire)
    r = afifa.repondre(RequeteChat(message="Mets-les dans un tableau",
                                   history=[MessageHistorique(role="assistant", content=ZONES)]))
    assert "Dites-moi d'abord" not in r.message and "Agence Foncière Industrielle" in r.message
    assert r.source == "sans_ia" and r.tableau is None
