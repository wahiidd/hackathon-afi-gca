"""D-BNF4 : sans LLM, Afifa répond quand même, avec un plan d'outils par règles et une réponse écrite par le code.

architecture.md §5 : « si l'appel d'outils échoue (LLM coupé), un plan d'outils par règles prend le relais :
l'intention est détectée par mots-clés et lexique ». Les chiffres viennent des mêmes outils, et la réponse passe
par le même vérificateur.
"""
import pytest

from commun.config import charger_config
from commun.llm.factice import panne

CONFIG = charger_config(env={})
COUPE = {CONFIG.moteurs.llm.principal.modele: [panne()], CONFIG.moteurs.llm.secours.modele: [panne()]}
NBSP = " "


def _requete(message, lang="auto"):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message, lang=lang)


def test_sans_llm_le_plan_par_regles_trouve_les_zones(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer(COUPE)
    reponse = afifa.repondre(_requete("Je cherche un terrain de 3000 m² à Sfax"))
    assert reponse.source == "sans_ia" and reponse.verification.ok, reponse.verification.rejets
    appels = [dict(r.url.params) for r in plateforme_enregistree.requetes if r.url.path == "/tools/search_zones"]
    assert appels[0] == {"governorate": "Sfax", "min_area_m2": "3000", "limit": "5"}
    assert "[[ZONE:931011:MENZEL CHEKIR]]" in reponse.message and f"2{NBSP}909" in reponse.message
    assert reponse.sources and reponse.notes


@pytest.mark.parametrize("message, lang", [("n7eb 9at3a 3000 metre f Sfax", "tn"),
                                           ("أبحث عن أرض 3000 متر في صفاقس", "ar")])
def test_sans_llm_les_criteres_sont_lus_dans_d_autres_langues(fabriquer, plateforme_enregistree, message, lang):
    afifa, _ = fabriquer(COUPE)
    reponse = afifa.repondre(_requete(message, lang))
    appels = [dict(r.url.params) for r in plateforme_enregistree.requetes if r.url.path == "/tools/search_zones"]
    assert appels[0] == {"governorate": "Sfax", "min_area_m2": "3000", "limit": "5"}
    assert reponse.verification.ok, reponse.verification.rejets


def test_sans_llm_et_sans_critere_le_message_poli_et_le_contact(fabriquer):
    afifa, _ = fabriquer(COUPE)
    reponse = afifa.repondre(_requete("J'ai une question"))          # « Bonjour » : accueil sans LLM (D-GR5)
    assert reponse.source == "sans_ia" and reponse.verification.ok
    assert CONFIG.afifa.contact_afi.texte in reponse.message


def test_apres_deux_rejets_la_reponse_du_code_reprend_le_detail_d_une_zone(fabriquer):
    from commun.llm.factice import outils, texte
    principal = CONFIG.moteurs.llm.principal.modele
    afifa, _ = fabriquer({principal: [outils([("zone_details", {"code_zone": "931208"})]), texte("Prix : 99 DT.")]})
    reponse = afifa.repondre(_requete("Donne-moi le détail de la zone 931208"))
    assert reponse.source == "sans_ia" and reponse.verification.ok, reponse.verification.rejets
    assert "[[ZONE:931208:" in reponse.message and "100 DT/m²" in reponse.message


def test_apres_deux_rejets_la_reponse_du_code_reprend_le_change(fabriquer):
    from commun.llm.factice import outils, texte
    principal = CONFIG.moteurs.llm.principal.modele
    afifa, _ = fabriquer({principal: [outils([("exchange_rate", {"currency": "EUR", "amount_tnd": 100000})]),
                                      texte("Environ 30 000 EUR.")]})
    reponse = afifa.repondre(_requete("Combien font 100000 dinars en euros ?"))
    assert reponse.source == "sans_ia" and reponse.verification.ok, reponse.verification.rejets
    assert "29" in reponse.message and "EUR" in reponse.message


# ---------------------------------------------------------------- étude du 27/11 : réponses du code moins vagues

def _deux_rejets(appel):
    from commun.llm.factice import outils, texte
    return {CONFIG.moteurs.llm.principal.modele: [outils([appel]), texte("Environ 45 unités."),
                                                  texte("Environ 45 unités.")]}


def test_sans_ia_le_cours_seul_s_ecrit_pour_une_unite_de_devise(fabriquer):
    """C07 : sans montant en dinars, la réponse du code donne le cours (« 1 EUR = … DT »), pas un refus vague."""
    afifa, _ = fabriquer(_deux_rejets(("exchange_rate", {"currency": "EUR"})))
    reponse = afifa.repondre(_requete("Combien vaut 1 EUR en dinars ?"))
    assert reponse.source == "sans_ia" and reponse.verification.ok, reponse.verification.rejets
    assert "1 EUR" in reponse.message and "3,3973" in reponse.message


def test_sans_ia_les_regles_d_une_zone_sans_cahier_le_disent(fabriquer):
    """L05 : zone sans cahier de zone → « on ne sait pas », au lieu de « je ne peux pas rédiger »."""
    afifa, _ = fabriquer(_deux_rejets(("zone_rules", {"code_zone": "931011", "activity": "usine plastique"})))
    reponse = afifa.repondre(_requete("Une usine plastique est-elle permise dans la zone 931011 ?"))
    assert reponse.source == "sans_ia" and reponse.verification.ok, reponse.verification.rejets
    assert "cahier de zone" in reponse.message and "[[ZONE:931011" in reponse.message


def test_sans_ia_une_recherche_sans_resultat_le_dit(fabriquer):
    """A06 : recherche vide → « aucune zone ne correspond », pas « réessayez dans un instant »."""
    afifa, _ = fabriquer(_deux_rejets(("search_zones", {"min_area_m2": 1000000, "limit": 5})))
    reponse = afifa.repondre(_requete("Un terrain de 1000000 m²"))
    assert reponse.source == "sans_ia" and "aucune zone" in reponse.message.lower() and "réessayer" not in reponse.message
    assert CONFIG.afifa.contact_afi.texte in reponse.message
