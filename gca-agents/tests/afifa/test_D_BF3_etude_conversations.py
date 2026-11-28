"""D-BF3, D-BNF17 : outils/etude_conversations.py rejoue des conversations longues avec l'historique réel."""
from commun.config import charger_config
from commun.llm.factice import outils, texte
from outils.etude_conversations import charger, jouer, langue_juste, rapport

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele


def test_le_jeu_a_des_conversations_longues_dont_trois_en_tunisien():
    conversations = charger()
    assert len(conversations) >= 6 and all(len(c["tours"]) >= 6 for c in conversations)
    assert sum(c["langue"] == "tn" for c in conversations) >= 3


def test_l_historique_reel_s_accumule_et_les_criteres_sont_controles(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [texte("Bonjour ! Que cherchez-vous ?"),
                                         outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                         texte("Voici des zones à Sfax.")]})
    cv = [{"id": "X", "langue": "fr", "tours": [{"message": "J'ai une question"},
                                                {"message": "Un terrain à Sfax", "garde": {"governorate": "Sfax"}}]}]
    tours = jouer(afifa, cv)
    assert [t.historique for t in tours] == [0, 2] and tours[1].garde_ok
    assert any(m["role"] == "assistant" for m in faux.requetes[1]["messages"])     # la réponse du tour 1 est relue
    assert langue_juste(tours[0]) and "| X | fr | 2 |" in rapport(tours, PRINCIPAL)
