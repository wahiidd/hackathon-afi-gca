"""B09 (décision Q41) : ce que la mesure finale de B07 a montré, corrigé.

1. D-BF10 : après une recherche vide, si le LLM ne fait pas la recherche élargie, **le code la fait** (surface
   retirée, lieu gardé), puis le LLM rédige avec les résultats. Mesure du 27/11 : le 14B ne l'a fait que
   3 fois sur 4, et 0 fois sur 2 par l'API.
2. D-BNF1, D-BNF4 : le second essai demande une réponse **écrite autrement**, avec une température plus haute :
   au second essai, le modèle renvoyait exactement le texte refusé, d'où le repli sans IA (3,3 %, Q32).
"""
from commun.config import charger_config
from commun.llm.factice import outils, texte

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele
SFAX_3000 = {"governorate": "Sfax", "min_area_m2": 3000, "limit": 5}
SFAX = {"governorate": "Sfax", "limit": 5}


def _requete(message="Je cherche un terrain de 3000 m² à Sfax"):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message)


def _recherches(plateforme):
    return [dict(r.url.params) for r in plateforme.requetes if r.url.path == "/tools/search_zones"]


def _gabarit(t):
    z = "{" + t.balise_de("zone:931011") + "}"
    return f"Aucun lot de 3000 m² à Sfax. {z} a un plus grand lot de {{{t.trouver('zone:931011', 'largest_available_m2').id}}} m²."


# ---------------------------------------------------------------- 1. l'élargissement par le code

def test_si_le_llm_n_elargit_pas_le_code_fait_la_recherche_elargie(fabriquer, table_attendue, plateforme_enregistree):
    t = table_attendue("search_zones_sfax_3000", "search_zones_sfax")
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX_3000)]),
                                         texte("Je n'ai trouvé aucune zone. Précisez votre région."),
                                         texte(_gabarit(t))]})
    reponse, tour = afifa.repondre_et_tracer(_requete())
    assert _recherches(plateforme_enregistree) == [{"governorate": "Sfax", "min_area_m2": "3000", "limit": "5"},
                                                   {"governorate": "Sfax", "limit": "5"}]
    assert tour.elargi_par_code
    assert "[[ZONE:931011:MENZEL CHEKIR]]" in reponse.message and reponse.verification.ok
    dernier = [m for m in faux.requetes[-1]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "MENZEL CHEKIR" in dernier and "élargie par le code" in dernier


def test_si_le_llm_elargit_lui_meme_le_code_n_ajoute_rien(fabriquer, table_attendue, plateforme_enregistree):
    t = table_attendue("search_zones_sfax_3000", "search_zones_sfax")
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX_3000)]), outils([("search_zones", SFAX)]),
                                      texte(_gabarit(t))]})
    reponse, tour = afifa.repondre_et_tracer(_requete())
    assert len(_recherches(plateforme_enregistree)) == 2 and not tour.elargi_par_code
    assert reponse.verification.ok


def test_une_recherche_a_un_seul_critere_n_est_pas_elargie(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"min_area_m2": 3000, "limit": 5})]),
                                      texte("Voici.")]})
    _, tour = afifa.repondre_et_tracer(_requete("Un terrain de 3000 m²"))
    assert len(_recherches(plateforme_enregistree)) == 1 and not tour.elargi_par_code


# ---------------------------------------------------------------- 2. le second essai, écrit autrement

def test_le_second_essai_demande_une_reponse_ecrite_autrement_et_plus_variee(fabriquer, table_attendue):
    t = table_attendue("search_zones_sfax")
    z = "{" + t.balise_de("zone:931011") + "}"
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX)]), texte(f"{z} : 45 DT/m²."),
                                         texte(f"{z} : {{{t.trouver('zone:931011', 'price_m2').id}}} DT/m².")]})
    reponse = afifa.repondre(_requete("Un terrain à Sfax"))
    assert reponse.source == "llm" and reponse.verification.ok
    premier, second = faux.requetes[1], faux.requetes[2]
    assert "autrement" in second["messages"][-1]["content"]
    principal = CONFIG.moteurs.llm.principal
    assert premier["options"]["temperature"] == principal.temperature
    assert second["options"]["temperature"] == principal.temperature_reessai > principal.temperature
