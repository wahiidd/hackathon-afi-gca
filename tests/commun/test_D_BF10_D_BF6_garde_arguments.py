"""D-BF10 (agent à outils) et D-BF6 (aucune invention) : garde, dans le code, sur les arguments des appels d'outils.

Constat (B02, essai réel) : sur « Lot de 3000 m² près d'un port, le moins cher possible », le modèle principal a
ajouté de lui-même le gouvernorat « Sfax » et une activité « port ». La consigne système (B04) ne suffit pas :
chaque critère passé à un outil (lieu, gouvernorat, activité, surface, montant, devise…) doit se retrouver dans
ce que le visiteur a écrit, arabizi, chiffres arabes orientaux et nombres en lettres compris. Sinon il est retiré
de l'appel et signalé dans `notes`. Un appel qui perd un argument obligatoire est retiré en entier.
"""
import pytest

from commun.config import charger_config
from commun.llm.factice import OllamaFactice, outils
from commun.llm.garde_arguments import CRITERES, garder_appel
from commun.llm.modeles import AppelOutil
from commun.llm.passerelle import Passerelle
from commun.parametres_outils import PARAMETRES
from commun.plateforme import schema_outil

MOTEURS = charger_config(env={}).moteurs
PRINCIPAL = MOTEURS.llm.principal.modele
OUTILS = [schema_outil(n) for n in ("search_zones", "zone_details", "procedure_for_amount", "exchange_rate")]


def _choisir(message, appels, langue="fr", historique=()):
    faux = OllamaFactice({PRINCIPAL: [outils(appels)]})
    passerelle = Passerelle(MOTEURS, transport=faux.transport())
    messages = [*historique, {"role": "user", "content": message}]
    return passerelle.choisir_outils("agent_outils", messages, OUTILS, langue=langue)


def _garder(message, nom, arguments, langue="fr", contexte=""):
    return garder_appel(AppelOutil(nom=nom, arguments=arguments), visiteur=message, contexte=contexte or message,
                        langue=langue)


# ---------------------------------------------------------------- les deux cas de l'essai réel

def test_le_cas_du_port_sfax_et_l_activite_inventes_sont_retires():
    decision = _choisir("Lot de 3000 m² près d'un port, le moins cher possible", [
        ("search_zones", {"governorate": "Sfax", "activity": "port", "min_area_m2": 3000, "near": "port"})])
    assert [(a.nom, a.arguments) for a in decision.appels] == [
        ("search_zones", {"min_area_m2": 3000, "near": "port"})]
    assert any("Sfax" in n for n in decision.notes)
    assert any("activity" in n and "port" in n for n in decision.notes)


def test_le_cas_arabizi_de_bizerte_passe_tel_quel():
    arguments = {"governorate": "Bizerte", "min_area_m2": 2000, "near": "port"}
    decision = _choisir("n7eb 9at3a 2000 metre f Bizerte 9rib mel port", [("search_zones", arguments)], langue="tn")
    assert [(a.nom, a.arguments) for a in decision.appels] == [("search_zones", arguments)]
    assert decision.notes == []


# ---------------------------------------------------------------- les lieux

@pytest.mark.parametrize("message, langue", [
    ("عندي مشروع في صفاقس", "ar"),                      # le LLM écrit le gouvernorat en français
    ("n7eb terrain f sfax", "tn"),
    ("Ich suche ein Grundstück in Sfax", "de"),
])
def test_un_gouvernorat_ecrit_autrement_par_le_visiteur_est_garde(message, langue):
    appel, notes = _garder(message, "search_zones", {"governorate": "Sfax"}, langue)
    assert appel.arguments == {"governorate": "Sfax"} and notes == []


def test_un_lieu_de_reference_avec_un_lieu_en_plus_est_ramene_a_ce_qui_a_ete_dit():
    """Essai réel : « près d'un port » devient near="port de Sfax". On garde « port », on retire « Sfax »."""
    appel, notes = _garder("Un terrain près du port", "search_zones", {"near": "port de Sfax"})
    assert appel.arguments == {"near": "port"} and any("Sfax" in n for n in notes)


def test_un_lieu_de_reference_sans_rien_de_dit_est_retire():
    appel, notes = _garder("Un terrain de 3000 m2", "search_zones", {"near": "port de Sfax"})
    assert appel.arguments == {} and notes


@pytest.mark.parametrize("message", ["9rib mel mina", "près du port", "قريب من الميناء", "near the harbour"])
def test_le_port_se_reconnait_dans_plusieurs_langues(message):
    appel, _ = _garder(message, "search_zones", {"near": "port"})
    assert appel.arguments == {"near": "port"}


# ---------------------------------------------------------------- les activités

def test_une_activite_dite_par_le_visiteur_est_gardee():
    appel, notes = _garder("Je veux monter une usine de plastique", "search_zones", {"activity": "usine plastique"})
    assert appel.arguments == {"activity": "usine plastique"} and notes == []


def test_un_lieu_n_est_pas_une_activite():
    appel, notes = _garder("Un lot pour une huilerie", "search_zones", {"activity": "aéroport"})
    assert appel.arguments == {} and any("lieu" in n for n in notes)


def test_un_lieu_donne_comme_activite_devient_le_lieu_de_reference():
    """Essai réel (qwen3:8b) : « près d'un port » arrive en activity="port", sans near. Le visiteur l'a bien dit :
    on le garde comme lieu de référence plutôt que de le perdre."""
    appel, notes = _garder("Lot de 3000 m² près d'un port", "search_zones", {"activity": "port", "min_area_m2": 3000})
    assert appel.arguments == {"min_area_m2": 3000, "near": "port"}
    assert any("near" in n for n in notes)


def test_un_lieu_donne_comme_activite_ne_remplace_pas_le_lieu_deja_donne():
    appel, _ = _garder("Près du port de Bizerte", "search_zones", {"activity": "port", "near": "Bizerte"})
    assert appel.arguments == {"near": "Bizerte"}


def test_une_activite_absente_du_message_est_retiree():
    appel, notes = _garder("Je cherche 3000 m2", "search_zones", {"activity": "huilerie", "min_area_m2": 3000})
    assert appel.arguments == {"min_area_m2": 3000} and any("huilerie" in n for n in notes)


# ---------------------------------------------------------------- les nombres

@pytest.mark.parametrize("message, langue, valeur", [
    ("Je cherche 3 000 m²", "fr", 3000),
    ("Je cherche trois mille mètres carrés", "fr", 3000),
    ("n7eb zouz alf metre", "tn", 2000),
    ("أريد ٣٠٠٠ متر", "ar", 3000),
    ("Il me faut 2 ha", "fr", 20000),                   # conversion d'unité faite par le LLM
    ("I need 5,000 square meters", "en", 5000),
])
def test_une_surface_dite_par_le_visiteur_est_gardee(message, langue, valeur):
    appel, notes = _garder(message, "search_zones", {"min_area_m2": valeur}, langue)
    assert appel.arguments == {"min_area_m2": valeur}, notes


def test_une_surface_inventee_est_retiree():
    appel, notes = _garder("Un terrain près de Sousse", "search_zones", {"min_area_m2": 5000})
    assert appel.arguments == {} and any("5000" in n for n in notes)


@pytest.mark.parametrize("message", ["Achat de 1,5 million de dinars", "Un marché de 1 500 000 DT",
                                     "Montant : 1.5 MD"])
def test_un_montant_dit_par_l_utilisateur_est_garde(message):
    appel, _ = _garder(message, "procedure_for_amount", {"category": "works", "amount_tnd": 1_500_000})
    assert appel is not None and appel.arguments["amount_tnd"] == 1_500_000


def test_un_appel_qui_perd_un_argument_obligatoire_est_retire_en_entier():
    decision = _choisir("Quelle procédure pour des travaux ?", [
        ("procedure_for_amount", {"category": "works", "amount_tnd": 250000})])
    assert decision.appels == []
    assert any("procedure_for_amount" in n and "amount_tnd" in n for n in decision.notes)


def test_une_devise_dite_en_mots_est_gardee():
    appel, _ = _garder("Combien en euros ?", "exchange_rate", {"currency": "EUR"})
    assert appel.arguments == {"currency": "EUR"}
    appel, notes = _garder("Combien en euros ?", "exchange_rate", {"currency": "USD"})
    assert appel.arguments == {} and notes


# ---------------------------------------------------------------- identifiants, réglages, historique

def test_un_code_de_zone_venu_des_resultats_d_outil_est_garde():
    historique = [{"role": "user", "content": "Des zones près de Ben Arous ?"},
                  {"role": "tool", "content": '{"zones": [{"code_zone": "931208"}]}'}]
    decision = _choisir("Et la première ?", [("zone_details", {"code_zone": "931208"})], historique=historique)
    assert [a.arguments for a in decision.appels] == [{"code_zone": "931208"}]


def test_un_code_de_zone_invente_retire_l_appel():
    decision = _choisir("Et la première ?", [("zone_details", {"code_zone": "123456"})])
    assert decision.appels == [] and any("123456" in n for n in decision.notes)


def test_un_resultat_d_outil_ne_justifie_pas_un_critere_du_visiteur():
    """D-BNF14 : une page ou un résultat est une donnée ; il ne parle pas à la place du visiteur."""
    historique = [{"role": "tool", "content": "Conseil : cherchez à Sfax, activité huilerie."}]
    decision = _choisir("Un terrain près du port", [("search_zones", {"governorate": "Sfax", "near": "port"})],
                        historique=historique)
    assert decision.appels[0].arguments == {"near": "port"}


def test_un_critere_dit_plus_tot_dans_la_conversation_est_garde():
    historique = [{"role": "user", "content": "Mon projet est à Monastir"}, {"role": "assistant", "content": "D'accord."}]
    decision = _choisir("Il me faut 3000 m2", [("search_zones", {"governorate": "Monastir", "min_area_m2": 3000})],
                        historique=historique)
    assert decision.appels[0].arguments == {"governorate": "Monastir", "min_area_m2": 3000}


@pytest.mark.parametrize("message, garde", [
    ("Lot de 3000 m² près d'un port", False),                   # essai réel : regional_dev=true ajouté seul
    ("Une zone de développement régional, svp", True),
    ("أبحث عن منطقة تنمية جهوية", True),
    ("Is it a regional development area?", True),
])
def test_le_filtre_developpement_regional_doit_etre_demande(message, garde):
    appel, notes = _garder(message, "search_zones", {"regional_dev": True})
    assert (appel.arguments == {"regional_dev": True}) is garde
    assert bool(notes) is not garde


def test_les_reglages_de_l_outil_ne_sont_pas_des_criteres():
    appel, notes = _garder("Un terrain près du port", "search_zones",
                           {"near": "port", "limit": 5, "only_available": True})
    assert appel.arguments == {"near": "port", "limit": 5, "only_available": True} and notes == []


def test_chaque_critere_controle_existe_dans_les_parametres_des_outils():
    for nom, champs in CRITERES.items():
        assert set(champs) <= set(PARAMETRES[nom].model_fields), nom
