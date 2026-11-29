"""Essai de Wahid du 29/11 (« le tunisien n'est plus pris en charge ») : salutations tunisiennes, langue d'un message
français après une conversation en allemand, salutation seule, et tableau comparatif entre plusieurs lieux."""
import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.graphe.langue import detecter
from afifa.graphe.regles import gouvernorats
from afifa.traitement import accueil

ALLEMAND = [MessageHistorique(role="user", content="Guten tag"), MessageHistorique(role="assistant", content="Guten Tag!")]


def _req(message, *historique):
    return RequeteChat(message=message, history=[MessageHistorique(role=r, content=c) for r, c in historique])


@pytest.mark.parametrize("message, code, formules", [
    ("Ahla bik", "tn", {"salut"}), ("Ahla bik lebes alik ?", "tn", {"salut", "ca_va"}),
    ("chniya a7walek", "tn", {"ca_va"}), ("ya3tik essa7a", "tn", {"merci"}), ("bislema", "tn", {"au_revoir"}),
    ("aslema chnahwelek", "tn", {"salut", "ca_va"}), ("marhba bik", "tn", {"salut"})])
def test_les_salutations_tunisiennes_sont_comprises(message, code, formules):
    assert detecter(message).code == code and accueil.lire(message) == formules


@pytest.mark.parametrize("message, attendu", [
    ("Donne moi les meilleurs lots du kef", "fr"),      # gardait l'allemand de la conversation
    ("Ahla bik lebes alik ?", "tn"),                     # répondu en allemand
    ("bonjour", "fr"), ("hallo", "de"), ("Hello", "en"),
    ("Nein, lieber in Gabès", "de")])                    # la relance courte allemande reste allemande
def test_la_langue_du_message_apres_une_conversation_en_allemand(message, attendu):
    assert detecter(message, "auto", ALLEMAND).code == attendu


def test_un_salut_tunisien_recoit_une_reponse_tunisienne(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Ahla bik lebes alik ?", ("user", "Guten tag"), ("assistant", "Guten Tag!")))
    assert faux.requetes == [] and r.langue.code == "tn" and r.intention == "conversation"
    assert r.message.startswith("Aslema ! Labes, el 7amdoulillah !")


def test_gouvernorats_dans_l_ordre():
    assert gouvernorats("la moins chère de sfax, Tunis, sousse et kef") == ["Sfax", "Tunis", "Sousse", "Kef"]


def test_tableau_comparatif_une_zone_par_lieu(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Genere un tableau comparatif entre la zone la moins chère de sfax, Tunis, sousse et kef"))
    assert faux.requetes == [] and r.intention == "presentation" and r.verification.ok
    zones = [l[0] for l in r.tableau["lignes"]]
    assert len(zones) == 3 and "MENZEL CHEKIR" in zones[0] and "EL KEF" in zones[2]     # Tunis : aucun lot libre


def test_le_llm_sait_qu_un_lieu_n_a_pas_de_zone(fabriquer):
    from commun.llm.factice import texte
    from tests.afifa.conftest import PRINCIPAL
    afifa, faux = fabriquer({PRINCIPAL: [texte("Voici la comparaison demandée, lieu par lieu.")]}, redaction=True)
    afifa.repondre(_req("Genere un tableau comparatif entre la zone la moins chère de sfax, Tunis, sousse et kef"))
    consigne = faux.requetes[0]["messages"][0]["content"]
    assert "la zone la moins chère" in consigne and "aucune zone de l'AFI n'a de lot libre à Tunis" in consigne
