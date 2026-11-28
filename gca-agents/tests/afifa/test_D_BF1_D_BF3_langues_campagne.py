"""D-BF1, D-BF3, D-BNF5 : les langues qui ne tenaient pas dans la campagne du 28/11 (docs/campagne_afifa.md).

Turc : 5 réponses sur 6 en français (« En ucuzu hangisi? » lu comme du français, « bölgesi » comme de l'allemand) ;
algérien et libyen lus comme du français ; « Mortgage registration certificate » lu comme du français ; en allemand,
l'explication du score en français. Décision Q63 : tn, dz et ly reçoivent les phrases relues du lexique tunisien.
"""
import pytest

from afifa.communication.contrat import RequeteChat
from afifa.graphe.langue import detecter, langue_de_reponse_fausse
from commun.langue.tunisien import textes
from commun.llm.factice import texte
from tests.afifa.conftest import PRINCIPAL


@pytest.mark.parametrize("message, code", [
    ("En ucuzu hangisi?", "tr"), ("Limana yakın sanayi bölgesi var mı?", "tr"),
    ("Sfax'ta 3000 m² sanayi arsası arıyorum", "tr"),
    ("wesh kayen terrain f Gabès, 10000 metre?", "dz"), ("nheb ndir usine plastique f Carthage", "dz"),
    ("shni el aradi el mawjouda f Kairouan?", "ly"), ("nabi ndir masna3 blastik f Carthage", "ly"),
    ("Mortgage registration certificate", "en"),
    # ce qui marchait reste juste
    ("Je cherche un terrain de 3000 m² à Sousse", "fr"), ("n7eb ardh 3000 metre f Monastir", "tn"),
    ("Ich suche ein Grundstück von 4000 m² in Sousse", "de"), ("Gerberei in Sousse, ist das möglich?", "de"),
    ("I'm looking for 5000 m² of industrial land in Sfax", "en"),
])
def test_la_langue_est_reconnue(message, code):
    assert detecter(message).code == code


@pytest.mark.parametrize("premier, relance, code", [
    ("shni el aradi el mawjouda f Kairouan?", "kam se3r el metr?", "ly"),
    ("wesh kayen terrain f Gabès, 10000 metre?", "w soum el metre?", "dz"),
    ("n7eb ardh f Sfax", "5000 metre", "tn"),
])
def test_une_relance_garde_le_dialecte_de_la_conversation(premier, relance, code):
    historique = [{"role": "user", "content": premier}, {"role": "assistant", "content": "…"}]
    assert detecter(relance, historique=historique).code == code


@pytest.mark.parametrize("code, reponse, fausse", [
    ("tr", "La zone {Z1} est la moins chère, avec un prix de {F1} DT/m² et des lots libres.", True),
    ("tr", "{Z1} en ucuz bölge : {F1} DT/m², {F2} boş arsa var.", False),
    ("de", "La zone {Z1} est la moins chère, avec un prix de {F1} DT/m² et des lots libres.", True),
    ("de", "Die günstigste Zone ist {Z1} mit einem Preis von {F1} DT/m², es gibt freie Grundstücke.", False),
    ("en", "The cheapest zone is {Z1}, at {F1} DT/m².", False),
    ("fr", "La zone {Z1} est la moins chère.", False),
])
def test_une_reponse_en_francais_a_une_question_en_turc_ou_en_allemand_est_refusee(code, reponse, fausse):
    assert langue_de_reponse_fausse(code, reponse) is fausse


def test_fil_complet_le_turc_recoit_une_reponse_en_turc(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bonjour, je suis Afifa et je peux vous aider pour la recherche de terrain."),
                                      texte("Merhaba! Size nasıl yardımcı olabilirim?")]})
    r, t = afifa.repondre_et_tracer(RequeteChat(message="Merhaba, en ucuz arsa hangisi?"))
    assert r.langue.code == "tr" and r.message.startswith("Merhaba")
    assert any("turc" in m for rejet in t.rejets for m in rejet)


def test_fil_complet_le_libyen_recoit_les_phrases_du_lexique(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Carthage is not industrial.")]})
    r = afifa.repondre(RequeteChat(message="nabi ndir masna3 blastik f Carthage"))
    assert r.langue.code == "ly" and r.verification.ok and r.score["valeur"] == 0
    assert r.message.startswith(textes("arabizi")["score_faible"].replace("{L}", "Carthage"))


def test_la_consigne_du_score_donne_la_langue_du_visiteur(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [texte("Carthage ist kein Industriegebiet.")]})
    afifa.repondre(RequeteChat(message="Usine de plastique à Carthage", lang="de"))
    consigne = [m for m in faux.requetes[0]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "Écris en allemand" in consigne


def test_la_phrase_francaise_passee_dans_la_campagne_est_maintenant_refusee():
    """R-tr.1 du 28/11 : un seul marqueur de la détection ; les mots fréquents des réponses la reconnaissent."""
    assert langue_de_reponse_fausse("tr", "Menzel Chekhir ({Z1}) a des lots libres de 2 unités, dont la plus grande "
                                          "mesure {F1} m². Cependant, cela ne correspond pas à votre demande.")


@pytest.mark.parametrize("langue", ["de", "tr"])
def test_le_repli_sans_ia_existe_en_allemand_et_en_turc(langue):
    from afifa.graphe.sans_ia import TEXTES
    assert set(TEXTES[langue]) == set(TEXTES["fr"])
    assert TEXTES[langue]["intro"] != TEXTES["fr"]["intro"]
