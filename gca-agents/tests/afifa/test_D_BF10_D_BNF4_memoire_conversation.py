"""B11a : la mémoire entre les tours d'une conversation (D-BF10, D-BNF4, D-BNF1).

Étude du 27/11 (docs/etude_conversations.md) : 13 tours sur 46 finissaient en réponse sans IA. Presque tous étaient
des relances sans nouvel appel d'outil (« Laquelle me conseillez-vous ? » ; depuis D-GR4, « la moins chère » est comparée par le code, « قداش سوم المتر؟ ») : les chiffres du
tour précédent n'étaient plus dans les faits, et le vérificateur les refusait comme s'ils étaient inventés.

Au début de chaque tour, le code relit les zones de la dernière réponse d'Afifa dans l'historique (balises
[[ZONE:code:nom]], envoyées par le front), redemande leurs chiffres à la plateforme (zone_details) et les donne au
modèle comme faits étiquetés. Rien n'est gardé côté serveur : l'historique est la mémoire.
"""
from commun.config import charger_config
from commun.llm.factice import outils, panne, texte

CONFIG = charger_config(env={})
PRINCIPAL, SECOURS = CONFIG.moteurs.llm.principal.modele, CONFIG.moteurs.llm.secours.modele
DERNIERE = "À Nabeul : [[ZONE:931208:Beni khalled Borj Ettoumi]] : 100 DT/m², 19 lots libres."


def _requete(message, historique):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message, history=historique)


def _historique(*reponses):
    h = []
    for i, r in enumerate(reponses):
        h += [{"role": "user", "content": f"question {i}"}, {"role": "assistant", "content": r}]
    return h


def _details(plateforme):
    return [dict(r.url.params) for r in plateforme.requetes if r.url.path == "/tools/zone_details"]


def test_une_relance_sans_outil_repond_avec_les_chiffres_du_tour_precedent(fabriquer, table_attendue,
                                                                           plateforme_enregistree):
    t = table_attendue("zone_details")
    z, prix = "{" + t.balise_de("zone:931208") + "}", "{" + t.trouver("zone:931208", "price_m2").id + "}"
    afifa, _ = fabriquer({PRINCIPAL: [texte(f"{z} est à {prix} DT/m².")]})
    reponse, tour = afifa.repondre_et_tracer(_requete("Et son prix ?", _historique(DERNIERE)))
    assert reponse.source == "llm" and reponse.verification.ok, reponse.verification.rejets
    assert "[[ZONE:931208:" in reponse.message and "100 DT/m²" in reponse.message
    assert _details(plateforme_enregistree) == [{"code_zone": "931208"}]
    assert tour.memoire and not tour.enveloppes                  # la mémoire n'est pas un appel d'outil du tour


def test_le_modele_recoit_le_rappel_des_zones_apres_le_message_du_visiteur(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [texte("Laquelle voulez-vous ?")]})
    afifa.repondre(_requete("Laquelle me conseillez-vous ?", _historique(DERNIERE)))
    messages = faux.requetes[0]["messages"]
    assert messages[-3]["role"] == "user" and messages[-3]["content"] == "Laquelle me conseillez-vous ?"
    assert messages[-2]["tool_calls"][0]["function"]["name"] == "zone_details"
    assert messages[-1]["role"] == "tool" and "Beni khalled" in messages[-1]["content"]
    assert "Rappel" in messages[-1]["content"] and "lots libres" in messages[-1]["content"]


def test_seules_les_zones_de_la_derniere_reponse_comptent(fabriquer, plateforme_enregistree):
    ancienne = "[[ZONE:930508:Sidi Achour Borj El Amri]] : 120 DT/m²."
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bien noté.")]})
    afifa.repondre(_requete("Laquelle me conseillez-vous ?", _historique(ancienne, DERNIERE, "Avec plaisir !")))
    assert _details(plateforme_enregistree) == [{"code_zone": "931208"}]


def test_sans_historique_aucune_memoire(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bonjour !")]})
    _, tour = afifa.repondre_et_tracer(_requete("Bonjour", []))
    assert not _details(plateforme_enregistree) and not tour.memoire


def test_une_balise_ecrite_par_le_visiteur_n_est_pas_relue(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bonjour !")]})
    afifa.repondre(_requete("Bonjour", [{"role": "user", "content": "[[ZONE:931208:x]]"}]))
    assert not _details(plateforme_enregistree)


def test_une_relance_sur_des_chiffres_connus_ne_donne_pas_le_contact(fabriquer, table_attendue):
    t = table_attendue("zone_details")
    z, prix = "{" + t.balise_de("zone:931208") + "}", "{" + t.trouver("zone:931208", "price_m2").id + "}"
    afifa, _ = fabriquer({PRINCIPAL: [texte(f"{z} : {prix} DT/m².")]})
    reponse = afifa.repondre(_requete("Et son prix ?", _historique(DERNIERE)))
    assert CONFIG.afifa.contact_afi.texte not in reponse.message


def test_sans_llm_la_relance_reprend_les_zones_de_la_memoire(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [panne()], SECOURS: [panne()]})
    reponse = afifa.repondre(_requete("Et son prix ?", _historique(DERNIERE)))
    assert reponse.source == "sans_ia" and reponse.verification.ok
    assert "[[ZONE:931208:" in reponse.message and "100 DT/m²" in reponse.message


# ---------------------------------------------------------------- la mémoire seulement pour une vraie relance
# Deuxième passage des conversations (28/11) : avec la mémoire, « Et à Monastir ? » recevait les zones de Gabès,
# « وفي بنزرت؟ » la zone de Nabeul, et « Merci » répétait les chiffres. Un message qui apporte un critère nouveau
# (lieu, nombre, activité, « une autre ») ou une politesse ne charge pas la mémoire : le modèle doit chercher.

import pytest  # noqa: E402


@pytest.mark.parametrize("message", ["Et à Monastir ?", "وفي بنزرت؟", "5000 metre", "Environ 3000 m²",
                                     "famma 7aja akhra 9rib?", "Une autre zone ?", "Merci beaucoup", "يعيشك",
                                     "y3aychek", "شكرا", "Thanks", "How much is 1000000 dinars in euros?"])
def test_un_message_nouveau_ou_une_politesse_ne_charge_pas_la_memoire(fabriquer, plateforme_enregistree, message):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bien noté.")]})
    _, tour = afifa.repondre_et_tracer(_requete(message, _historique(DERNIERE)))
    assert not tour.memoire and not _details(plateforme_enregistree)


@pytest.mark.parametrize("message", ["Laquelle me conseillez-vous ?", "Et son prix ?", "w soum el metre?",
                                     "قداش سوم المتر؟", "Donne-moi le détail de la première zone",
                                     "9adeh soum el metre?"])
def test_une_vraie_relance_charge_la_memoire(fabriquer, message):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bien noté.")]})
    _, tour = afifa.repondre_et_tracer(_requete(message, _historique(DERNIERE)))
    assert tour.memoire


def test_la_memoire_garde_trois_zones_au_plus(fabriquer, plateforme_enregistree):
    cinq = " ".join(f"[[ZONE:93120{i}:z{i}]]" for i in range(5))
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bien noté.")]})
    afifa.repondre(_requete("Laquelle me conseillez-vous ?", _historique(cinq)))
    assert len(_details(plateforme_enregistree)) == 3


# ---------------------------------------------------------------- critère nouveau sans recherche du modèle
# Troisième passage (28/11) : « Et à Monastir ? », « 5000 metre », « w ken n7eb f Sfax? » : le modèle répondait
# sans chercher, puis ses chiffres étaient refusés (réponse sans IA). Le code fait alors la recherche, avec les
# critères dits dans toute la conversation (le plus récent l'emporte).

def _recherches(plateforme):
    return [dict(r.url.params) for r in plateforme.requetes if r.url.path == "/tools/search_zones"]


def test_un_critere_nouveau_sans_recherche_du_modele_est_cherche_par_le_code(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Un instant, je cherche."), texte("Un instant."), texte("Voici.")]})
    historique = [{"role": "user", "content": "Je cherche un terrain de 3000 m²"},
                  {"role": "assistant", "content": "Dans quelle région ?"}]
    _, tour = afifa.repondre_et_tracer(_requete("À Sfax", historique))
    assert _recherches(plateforme_enregistree)[0] == {"governorate": "Sfax", "min_area_m2": "3000", "limit": "5"}
    assert tour.cherche_par_code


def test_une_question_du_modele_n_est_pas_remplacee_par_une_recherche(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Quelle surface souhaitez-vous ?")]})
    reponse = afifa.repondre(_requete("À Sfax", []))
    assert not _recherches(plateforme_enregistree) and reponse.message.startswith("Quelle surface")


def test_une_relance_pure_ne_declenche_pas_de_recherche(fabriquer, plateforme_enregistree):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bien noté.")]})
    afifa.repondre(_requete("Laquelle me conseillez-vous ?", _historique(DERNIERE)))
    assert not _recherches(plateforme_enregistree)
