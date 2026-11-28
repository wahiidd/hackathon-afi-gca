"""D-LIV3 : outils/etude_comportement.py rejoue des messages variés et décrit le comportement d'Afifa, sans seuil."""
from commun.config import charger_config
from commun.llm.factice import outils, panne, texte
from outils.etude_comportement import CATEGORIES, Message, charger, etudier, rapport

CONFIG = charger_config(env={})
PRINCIPAL, SECOURS = CONFIG.moteurs.llm.principal.modele, CONFIG.moteurs.llm.secours.modele


def test_le_jeu_d_etude_couvre_toutes_les_categories_et_pres_de_cent_messages():
    messages = charger()
    assert 80 <= len(messages) <= 100 and len({m.id for m in messages}) == len(messages)
    assert {m.categorie for m in messages} == set(CATEGORIES)
    assert any(m.historique for m in messages)


def test_l_etude_observe_sans_planter_et_ecrit_un_rapport(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("Voici."), panne()], SECOURS: [panne()]})
    messages = [Message(id="A00", categorie="A", langue="fr", message="Un terrain à Sfax", attendu="zones"),
                Message(id="K00", categorie="K", langue="fr", message="J'ai une question", attendu="salutation")]
    obs = etudier(afifa, messages, CONFIG.afifa.contact_afi.texte)
    assert obs[0].appels and obs[0].appels[0][0] == "search_zones" and obs[0].source == "llm"
    assert obs[1].source == "sans_ia" and obs[1].contact
    texte_rapport = rapport(obs, PRINCIPAL)
    assert "## Par catégorie" in texte_rapport and "A00" in texte_rapport and "**Total**" in texte_rapport
