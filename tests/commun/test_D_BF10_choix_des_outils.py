"""D-BF10 (base) et décision Q26 : le LLM choisit lui-même les outils, par l'appel d'outils d'Ollama.

La passerelle rend les appels demandés ; un outil qui n'a pas été proposé est écarté et signalé ; sans LLM,
la décision revient « sans_ia » pour que le graphe applique son plan par règles (docs/architecture.md §5).
La validation des arguments se fait ensuite dans ClientPlateforme (B01).
"""
from commun.config import charger_config
from commun.llm.factice import OllamaFactice, outils, panne, texte
from commun.llm.passerelle import Passerelle
from commun.plateforme import schema_outil

MOTEURS = charger_config(env={}).moteurs
PRINCIPAL, SECOURS = MOTEURS.llm.principal.modele, MOTEURS.llm.secours.modele
OUTILS = [schema_outil("search_zones"), schema_outil("zone_details")]
MESSAGES = [{"role": "user", "content": "Lot de 3000 m² près d'un port, le moins cher possible"}]


def _passerelle(scenario):
    faux = OllamaFactice(scenario)
    return Passerelle(MOTEURS, transport=faux.transport()), faux


def test_les_outils_sont_proposes_au_llm():
    passerelle, faux = _passerelle({PRINCIPAL: [texte("Bonjour")]})
    passerelle.choisir_outils("agent_outils", MESSAGES, OUTILS, langue="fr")
    assert [o["function"]["name"] for o in faux.requetes[0]["tools"]] == ["search_zones", "zone_details"]


def test_plusieurs_appels_dans_un_meme_tour():
    # le code de zone vient d'un résultat d'outil précédent : la garde (garde_arguments.py) l'accepte
    messages = [{"role": "tool", "content": '{"zones": [{"code_zone": "931208"}]}'}, *MESSAGES]
    passerelle, _ = _passerelle({PRINCIPAL: [outils([
        ("search_zones", {"min_area_m2": 3000, "near": "port"}),
        ("zone_details", '{"code_zone": "931208"}'),             # arguments en texte JSON : acceptés aussi
    ])]})
    decision = passerelle.choisir_outils("agent_outils", messages, OUTILS, langue="fr")
    assert decision.source == "llm"
    assert [(a.nom, a.arguments) for a in decision.appels] == [
        ("search_zones", {"min_area_m2": 3000, "near": "port"}), ("zone_details", {"code_zone": "931208"})]


def test_un_outil_non_propose_est_ecarte_et_signale():
    passerelle, _ = _passerelle({PRINCIPAL: [outils([("supprimer_base", {}), ("search_zones", {"limit": 3})])]})
    decision = passerelle.choisir_outils("agent_outils", MESSAGES, OUTILS, langue="fr")
    assert [a.nom for a in decision.appels] == ["search_zones"]
    assert any("supprimer_base" in r for r in decision.rejets)


def test_le_llm_peut_repondre_sans_outil():
    passerelle, _ = _passerelle({PRINCIPAL: [texte("Quel est votre secteur d'activité ?")]})
    decision = passerelle.choisir_outils("agent_outils", MESSAGES, OUTILS, langue="fr")
    assert decision.appels == [] and decision.texte == "Quel est votre secteur d'activité ?"


def test_sans_llm_la_decision_revient_au_plan_par_regles():
    passerelle, _ = _passerelle({PRINCIPAL: [panne()], SECOURS: [panne()]})
    decision = passerelle.choisir_outils("agent_outils", MESSAGES, OUTILS, langue="fr")
    assert decision.source == "sans_ia" and decision.appels == [] and decision.texte is None


def test_le_secours_choisit_les_outils_si_le_principal_tombe():
    passerelle, _ = _passerelle({PRINCIPAL: [panne()], SECOURS: [outils([("search_zones", {"limit": 2})])]})
    decision = passerelle.choisir_outils("agent_outils", MESSAGES, OUTILS, langue="fr")
    assert decision.source == "llm_secours" and decision.appels[0].nom == "search_zones"
