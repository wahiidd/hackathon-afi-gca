"""D-BF22 : guider l'investisseur vers le service de l'AFI dont il a besoin, par des questions à choix, même s'il ne
connaît pas le nom du service.

Critère du cahier [01] : « La banque me demande un papier pour mon prêt » mène, APRÈS UNE QUESTION, à l'attestation
d'insertion d'hypothèque, DANS CHACUNE DES 8 LANGUES. Le parcours est écrit par le code (décision Q58) : aucun appel
au LLM, donc le même résultat à chaque fois, même LLM coupé.
"""
import re

import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat

# La phrase du critère, dans les 8 langues (tn, dz, ly : en arabizi et en lettres arabes)
BANQUE = {
    "fr": "La banque me demande un papier pour mon prêt",
    "en": "The bank is asking me for a paper for my loan",
    "ar": "البنك يطلب مني وثيقة من أجل القرض",
    "tn": "el banka t7eb menni war9a 3la el kredi",
    "tn_ar": "البنكة تحب مني ورقة على خاطر الكريدي",
    "dz": "la banka rahi tetlab menni wra9a 3la el kridi",
    "dz_ar": "البنك راهو يطلب مني ورقة على القرض",
    "ly": "el masraf yebi menni wer9a 3la el 9ard",
    "ly_ar": "المصرف يبي مني ورقة عشان القرض",
    "de": "Die Bank verlangt von mir ein Papier für meinen Kredit",
    "tr": "Banka kredim için benden bir belge istiyor",
}
CHOIX = re.compile(r"\[\[CHOIX:([^\]]+)\]\]")


def _choix(message: str) -> list[str]:
    return CHOIX.findall(message)


@pytest.mark.parametrize("cle", list(BANQUE))
def test_la_banque_mene_apres_une_question_a_l_hypotheque(fabriquer, cle):
    afifa, faux = fabriquer({})                                    # aucun LLM : le parcours est écrit par le code
    phrase = BANQUE[cle]

    premiere = afifa.repondre(RequeteChat(message=phrase))
    boutons = _choix(premiere.message)
    assert premiere.verification.ok, premiere.verification.rejets
    assert 2 <= len(boutons) <= 5, premiere.message                # UNE question à choix
    assert premiere.intention == "service_afi"

    # Le visiteur clique sur le premier bouton (obtenir un prêt) : le front renvoie son libellé comme message
    historique = [MessageHistorique(role="user", content=phrase),
                  MessageHistorique(role="assistant", content=premiere.message)]
    seconde = afifa.repondre(RequeteChat(message=boutons[0], history=historique))
    assert seconde.verification.ok, seconde.verification.rejets
    assert seconde.intention == "service_afi"
    assert set(_choix(seconde.message)) <= set(seconde.suggestions)  # plus de question : la fiche (suggestions D-GR5)
    assert any(f.chemin == "chiffres.frais.valeur" and f.valeur == 50 for f in seconde.faits)
    assert "50" in seconde.message
    assert any("19" in (s.citation or "") for s in seconde.sources)   # fiche kb_qa n° 19 : l'hypothèque
    assert faux.requetes == []


@pytest.mark.parametrize("cle", list(BANQUE))
def test_la_question_est_dans_la_langue_du_visiteur(fabriquer, cle):
    afifa, _ = fabriquer({})
    reponse = afifa.repondre(RequeteChat(message=BANQUE[cle]))
    arabe = sum("؀" <= c <= "ۿ" for c in reponse.message) > 10
    assert arabe == (reponse.langue.ecriture == "arabe")


def test_le_nom_du_service_mene_directement_a_la_fiche(fabriquer):
    afifa, _ = fabriquer({})
    reponse = afifa.repondre(RequeteChat(message="Comment obtenir une attestation d'insertion d'hypothèque ?"))
    assert reponse.verification.ok
    assert set(_choix(reponse.message)) <= set(reponse.suggestions)
    assert "Attestation d'insertion d'hypothèque" in reponse.message


def test_mainlevee_n_est_pas_confondue_avec_l_hypotheque(fabriquer):
    afifa, _ = fabriquer({})
    reponse = afifa.repondre(RequeteChat(message="I need a mortgage release for my plot"))
    assert "Release certificate" in reponse.message


def test_une_recherche_de_terrain_n_est_pas_interceptee():
    """Le cœur de la démo reste au LLM : un lieu, une surface ou une activité, sans nom de service."""
    from afifa.services import orienter
    for message in ["Je veux acheter un lot à Sfax de 3000 m²", "terrain 3000 m² à Sfax",
                    "Quelles zones près de Bizerte ?", "Quel temps fera-t-il demain à Tunis ?",
                    "Je cherche un terrain prêt à construire", "nheb ard fi sfax"]:
        assert orienter(message, [], criteres_zone=bool(re.search(r"Sfax|sfax|Bizerte|3000", message))) is None, message


# Vraies questions de visiteurs de Dalila (knowledge.questions, lues le 28/11/2026, sans donnée personnelle) : les
# plus fréquentes, fautes comprises
VRAIES = [("Procédure d'acquisition ?", "plot_acquisition"), ("إجراءات الاقتناء؟", "plot_acquisition"),
          ("Procédure d acquisition ?", "plot_acquisition"), ("JE VEUX  faire demande  d'acquistion  LOT 13",
                                                               "plot_acquisition"),
          ("vente aux enchers", "auction"), ("vente aux enchères publiques de lots industriels de l'AFI ?", "auction"),
          ("comment avoir l'attestation des suvention regional", None)]


@pytest.mark.parametrize("message,service", VRAIES)
def test_les_vraies_questions_des_visiteurs(message, service):
    from afifa.services import orienter
    o = orienter(message, [], criteres_zone=False)
    if service is None:
        assert o.sorte == "hors_liste"
    else:
        assert (o.sorte, o.service) == ("service", service)


def test_aucun_message_des_etudes_n_est_intercepte(racine, vocabulaire):
    """Le moins d'impact : les messages des études et du jeu de test (recherche de zones, relances, hors domaine)
    restent sur le chemin habituel d'Afifa ; seule la démarche d'achat en tunisien, renvoyée à B14 par l'a_faire
    du 28/11, passe par les services."""
    import json

    import yaml

    from afifa.graphe import regles
    from afifa.graphe.langue import detecter
    from afifa.services import orienter
    messages: set[str] = set()

    def parcourir(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("message", "question") and isinstance(v, str):
                    messages.add(v)
                else:
                    parcourir(v)
        elif isinstance(x, list):
            for v in x:
                parcourir(v)
    fichiers = [*(racine / "tests" / "jeu_test").rglob("*"), racine / "docs" / "etude_comportement.json",
                racine / "docs" / "etude_conversations.json"]
    for p in fichiers:
        if p.suffix == ".json":
            parcourir(json.loads(p.read_text(encoding="utf-8")))
        elif p.suffix in (".yaml", ".yml"):
            parcourir(yaml.safe_load(p.read_text(encoding="utf-8")))
    assert len(messages) > 100
    pris = [m for m in messages
            if orienter(m, [], bool(regles.criteres(m, detecter(m, "auto").code, vocabulaire))) is not None]
    assert pris == ["behi, chnowa lezem na3mel bech nechri?"]


def test_une_demarche_d_achat_en_tunisien_recoit_la_question_des_services():
    """a_faire du 28/11 (B10-tn) : « chnowa lezem na3mel bech nechri? » recevait les zones en mémoire."""
    from afifa.services import orienter
    o = orienter("chnowa lezem na3mel bech nechri?", [], criteres_zone=False)
    assert (o.sorte, o.services) == ("question", ["plot_acquisition", "auction"])
