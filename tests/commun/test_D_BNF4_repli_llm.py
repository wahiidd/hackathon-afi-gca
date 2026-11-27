"""D-BNF4 : en cas de panne d'un moteur, une réponse en texte arrive quand même ; aucun message d'erreur brut.

Critère du cahier [01] (BNF4) : « Aucun message d'erreur brut ».
Repli en cascade (docs/architecture.md §4.2) : modèle principal, puis modèle de secours, puis réponse sans IA,
le tout dans un budget de temps (D-BNF2 : 35 s au plus).
"""
import time

import pytest
from pydantic import BaseModel

from commun.config import charger_config
from commun.llm.factice import OllamaFactice, absent, erreur_serveur, lent, panne, texte
from commun.llm.passerelle import Passerelle
from commun.llm.sans_ia import message_indisponible

MOTEURS = charger_config(env={}).moteurs
PRINCIPAL, SECOURS = MOTEURS.llm.principal.modele, MOTEURS.llm.secours.modele
MESSAGES = [{"role": "user", "content": "Je cherche un terrain à Sfax"}]
MOTS_D_ERREUR_BRUTE = ("Traceback", "Exception", "Error", "httpx", "ConnectError", "404", "500", "timeout")


def _passerelle(scenario, **options):
    faux = OllamaFactice(scenario)
    return Passerelle(MOTEURS, transport=faux.transport(), **options), faux


def test_le_modele_principal_repond(racine):
    passerelle, faux = _passerelle({PRINCIPAL: [texte("Voici trois zones.")]})
    sortie = passerelle.generer("redaction", MESSAGES, langue="fr")
    assert (sortie.source, sortie.texte, sortie.modele) == ("llm", "Voici trois zones.", PRINCIPAL)
    assert faux.modeles_appeles() == [PRINCIPAL]


@pytest.mark.parametrize("probleme", [panne(), lent(), absent(), erreur_serveur()],
                         ids=["panne", "lent", "modele_absent", "erreur_500"])
def test_le_secours_prend_le_relais(probleme):
    passerelle, faux = _passerelle({PRINCIPAL: [probleme], SECOURS: [texte("Réponse du secours.")]})
    sortie = passerelle.generer("redaction", MESSAGES, langue="fr")
    assert (sortie.source, sortie.texte, sortie.modele) == ("llm_secours", "Réponse du secours.", SECOURS)
    assert [e.ok for e in sortie.essais] == [False, True]


def test_sans_aucun_llm_la_reponse_sans_ia_arrive():
    passerelle, _ = _passerelle({PRINCIPAL: [panne()], SECOURS: [panne()]})
    sortie = passerelle.generer("redaction", MESSAGES, langue="fr",
                                repli=lambda: "3 zones trouvées dans les données de l'AFI.")
    assert sortie.source == "sans_ia"
    assert sortie.texte == "3 zones trouvées dans les données de l'AFI."


@pytest.mark.parametrize("langue", ["tn", "fr", "en", "ar", "dz", "ly", "de", "tr"])
def test_sans_llm_ni_repli_un_message_poli_dans_la_langue(langue):
    passerelle, _ = _passerelle({PRINCIPAL: [panne()], SECOURS: [absent()]})
    sortie = passerelle.generer("redaction", MESSAGES, langue=langue)
    assert sortie.source == "sans_ia"
    assert sortie.texte == message_indisponible(langue)
    assert not any(mot in sortie.texte for mot in MOTS_D_ERREUR_BRUTE)


def test_ollama_vraiment_injoignable_ne_leve_aucune_exception(tmp_path, racine):
    moteurs = charger_config(env={"OLLAMA_URL": "http://127.0.0.1:9"}).moteurs
    debut = time.monotonic()
    sortie = Passerelle(moteurs).generer("redaction", MESSAGES, langue="fr")
    assert sortie.source == "sans_ia" and sortie.texte
    assert time.monotonic() - debut < 5


def test_le_budget_de_temps_est_respecte():
    """Si le principal a consommé tout le budget, on ne tente pas le secours : réponse sans IA tout de suite."""
    maintenant = [0.0]

    def principal_trop_long(corps):
        maintenant[0] += 100                   # 100 s « passent » pendant l'essai
        return lent()(corps)
    passerelle, faux = _passerelle({PRINCIPAL: [principal_trop_long], SECOURS: [texte("trop tard")]},
                                   horloge=lambda: maintenant[0])
    sortie = passerelle.generer("redaction", MESSAGES, langue="fr")
    assert sortie.source == "sans_ia"
    assert faux.modeles_appeles() == [PRINCIPAL]


class Intention(BaseModel):
    type: str
    surface_m2: int | None = None


def test_sortie_structuree_validee():
    passerelle, faux = _passerelle({PRINCIPAL: [texte('{"type": "recherche_terrain", "surface_m2": 3000}')]})
    sortie = passerelle.generer("comprehension", MESSAGES, schema=Intention, langue="fr")
    assert sortie.objet == Intention(type="recherche_terrain", surface_m2=3000)
    assert faux.requetes[0]["format"] == Intention.model_json_schema()


def test_sortie_structuree_invalide_est_redemandee_une_fois():
    passerelle, faux = _passerelle({PRINCIPAL: [texte("pas du JSON"), texte('{"type": "aides"}')]})
    sortie = passerelle.generer("comprehension", MESSAGES, schema=Intention, langue="fr")
    assert sortie.source == "llm" and sortie.objet.type == "aides"
    assert faux.modeles_appeles() == [PRINCIPAL, PRINCIPAL]


def test_sortie_structuree_deux_fois_invalide_passe_au_secours():
    passerelle, faux = _passerelle({PRINCIPAL: [texte("{faux")], SECOURS: [texte('{"type": "procedure"}')]})
    sortie = passerelle.generer("comprehension", MESSAGES, schema=Intention, langue="fr")
    assert sortie.source == "llm_secours" and sortie.objet.type == "procedure"
    assert faux.modeles_appeles() == [PRINCIPAL, PRINCIPAL, SECOURS]


def test_une_reponse_vide_compte_comme_une_panne():
    passerelle, _ = _passerelle({PRINCIPAL: [texte("   ")], SECOURS: [texte("Bonjour.")]})
    assert passerelle.generer("redaction", MESSAGES, langue="fr").source == "llm_secours"


@pytest.mark.parametrize("brut, propre", [
    ("<think>\nJe réfléchis…\n</think>\n\nVoici trois zones.", "Voici trois zones."),
    ("<think></think>Voici trois zones.", "Voici trois zones."),
    ("Voici trois zones.", "Voici trois zones."),
])
def test_les_traces_de_reflexion_sont_retirees(brut, propre):
    """Risque R16 : des balises <think> peuvent rester même réflexion coupée ; elles ne sortent jamais."""
    passerelle, _ = _passerelle({PRINCIPAL: [texte(brut)]})
    assert passerelle.generer("redaction", MESSAGES, langue="fr").texte == propre


def test_une_trace_de_reflexion_non_fermee_est_refusee():
    passerelle, _ = _passerelle({PRINCIPAL: [texte("<think>je commence à réfléchir sans finir")],
                                 SECOURS: [texte("Réponse propre.")]})
    sortie = passerelle.generer("redaction", MESSAGES, langue="fr")
    assert sortie.source == "llm_secours" and sortie.texte == "Réponse propre."
