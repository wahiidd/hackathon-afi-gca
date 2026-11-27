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
    reponse = afifa.repondre(_requete("Bonjour"))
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
