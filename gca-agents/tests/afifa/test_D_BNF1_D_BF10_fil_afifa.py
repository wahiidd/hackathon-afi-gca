"""Le fil complet d'Afifa (B04) : question → le LLM choisit les outils → faits → gabarit → contrôle → réponse.

Exigences : D-BNF1 (chiffres tirés des outils, rattachés à leur zone), D-BF10 (plusieurs tours d'outils),
Q29 (un nouvel essai avec la raison du rejet, puis réponse sans IA), Q26 (barrières : 3 tours au plus, erreur
d'outil renvoyée au LLM). Données réelles enregistrées le 27/11/2026 : à Sfax, aucune zone n'a de lot libre
de 3 000 m² ; la seule zone avec des lots libres, Menzel Chekir, a un plus grand lot de 2 909 m².
"""
from commun.config import charger_config
from commun.llm.factice import outils, panne, texte

MOTEURS = charger_config(env={}).moteurs
PRINCIPAL, SECOURS = MOTEURS.llm.principal.modele, MOTEURS.llm.secours.modele

QUESTION = "Je cherche un terrain de 3000 m² à Sfax"
SFAX_3000 = {"governorate": "Sfax", "min_area_m2": 3000, "limit": 5}
SFAX = {"governorate": "Sfax", "limit": 5}
TOUT_3000 = {"min_area_m2": 3000, "limit": 5}
NBSP = " "


def _F(table, entite, cle):
    return "{" + table.trouver(entite, cle).id + "}"


def _Z(table, entite):
    return "{" + table.balise_de(entite) + "}"


def _requete(message=QUESTION, **autres):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message, **autres)


def _gabarit_sfax(t):
    return (f"À Sfax, aucune zone n'a de lot libre de 3000 m². {_Z(t, 'zone:931011')} a un plus grand lot de "
            f"{_F(t, 'zone:931011', 'largest_available_m2')} m², à {_F(t, 'zone:931011', 'price_m2')} DT/m².\n\n"
            f"Ailleurs, {_Z(t, 'zone:931104')} a des lots jusqu'à {_F(t, 'zone:931104', 'largest_available_m2')} m².")


def test_le_fil_complet_trouve_qu_il_n_y_a_rien_a_sfax_et_propose_mieux(fabriquer, table_attendue):
    t = table_attendue("search_zones_sfax_3000", "search_zones_sfax", "search_zones_3000")
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX_3000)]),
                                           outils([("search_zones", SFAX), ("search_zones", TOUT_3000)]),
                                           texte(_gabarit_sfax(t))]})
    reponse = afifa.repondre(_requete())
    assert reponse.source == "llm" and reponse.verification.ok, reponse.verification.rejets
    assert "[[ZONE:931011:MENZEL CHEKIR]]" in reponse.message
    assert f"2{NBSP}909 m²" in reponse.message and "38 DT/m²" in reponse.message
    assert "{F" not in reponse.message and "{Z" not in reponse.message
    assert {s.source_id for s in reponse.sources} >= {"afi_dump"}
    assert all(s.date for s in reponse.sources if s.source_id == "afi_dump")
    assert any("price_m2 null" in n for n in reponse.notes)                   # note d'outil transmise
    assert {f.valeur for f in reponse.faits} >= {2909, 38}
    assert reponse.criteres == {"surface_m2": 3000, "gouvernorat": "Sfax"}
    assert len(faux.requetes) == 3


def test_un_chiffre_invente_donne_un_nouvel_essai_avec_la_raison(fabriquer, table_attendue):
    t = table_attendue("search_zones_sfax_3000", "search_zones_sfax", "search_zones_3000")
    faux_gabarit = f"{_Z(t, 'zone:931011')} : 45 DT/m²."
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX_3000)]),
                                           outils([("search_zones", SFAX), ("search_zones", TOUT_3000)]),
                                           texte(faux_gabarit), texte(_gabarit_sfax(t))]})
    reponse = afifa.repondre(_requete())
    assert reponse.source == "llm" and reponse.verification.ok
    assert "45" not in reponse.message
    assert "45" in faux.requetes[3]["messages"][-1]["content"]               # la raison du rejet est donnée
    assert "tools" not in faux.requetes[3]


def test_deux_rejets_donnent_une_reponse_sans_ia_tiree_des_memes_outils(fabriquer, table_attendue):
    t = table_attendue("search_zones_sfax_3000", "search_zones_sfax", "search_zones_3000")
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX_3000)]),
                                           outils([("search_zones", SFAX), ("search_zones", TOUT_3000)]),
                                           texte(f"{_Z(t, 'zone:931011')} : 45 DT/m².")]})
    reponse = afifa.repondre(_requete())
    assert reponse.source == "sans_ia" and reponse.verification.ok, reponse.verification.rejets
    assert "[[ZONE:931011:MENZEL CHEKIR]]" in reponse.message and "45" not in reponse.message
    assert len(faux.requetes) == 4                                           # 2 tours d'outils + 2 rédactions


def test_une_erreur_d_outil_est_renvoyee_au_llm(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", {"near": "port", "limit": 5})]),
                                           texte("Près de quel port ou de quelle ville cherchez-vous ?")]})
    reponse = afifa.repondre(_requete("Un terrain près du port"))
    retour = [m for m in faux.requetes[1]["messages"] if m["role"] == "tool"]
    assert retour and "unknown place" in retour[-1]["content"]
    assert reponse.verification.ok and "port" in reponse.message


def test_au_plus_trois_tours_d_outils(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", SFAX)]), outils([("search_zones", SFAX)]),
                                           outils([("search_zones", SFAX)]), texte("Voici ce que j'ai trouvé.")]})
    afifa.repondre(_requete("Un terrain à Sfax"))
    assert [("tools" in r) for r in faux.requetes] == [True, True, True, False]


def test_une_activite_non_dite_est_retiree_et_le_llm_doit_demander_une_precision(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", {"activity": "huilerie", **SFAX})]),
                                           texte("Quelle est l'activité de votre projet ?")]})
    reponse = afifa.repondre(_requete("Un terrain à Sfax pour mon projet"))
    # Le contrôle parle au LLM par un message « tool » : le gabarit de Qwen3 n'affiche pas un message « system »
    # au milieu de la conversation, et un message « user » serait pris pour le visiteur par la garde.
    controle = [m["content"] for m in faux.requetes[1]["messages"] if m["role"] == "tool"]
    assert any("précision" in s and "activité" in s for s in controle)
    assert reponse.verification.ok


def test_la_question_a_choix_pose_des_balises_choix(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [
        outils([("poser_question_a_choix", {"question": "Quelle activité ?", "choix": ["Huilerie", "Plasturgie"]})]),
        texte("Quelle est l'activité de votre projet ?")]})
    reponse = afifa.repondre(_requete("Un terrain à Sfax"))
    assert "[[CHOIX:Huilerie]]" in reponse.message and "[[CHOIX:Plasturgie]]" in reponse.message


def test_le_secours_prend_le_relais_si_le_principal_tombe(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [panne()], SECOURS: [outils([("search_zones", SFAX)]),
                                                               texte("Voici une zone à Sfax.")]})
    reponse = afifa.repondre(_requete("Un terrain à Sfax"))
    assert reponse.source == "llm_secours" and reponse.verification.ok


def test_les_choix_en_double_sont_retires(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [
        outils([("poser_question_a_choix", {"question": "?", "choix": ["Sardine", "Sardine", "Conserverie"]})]),
        texte("Quelle est votre activité ?")]})
    reponse = afifa.repondre(_requete("Un terrain à Sfax"))
    assert reponse.message.count("[[CHOIX:Sardine]]") == 1 and "[[CHOIX:Conserverie]]" in reponse.message


def test_le_conseil_d_elargir_garde_le_lieu_et_retire_d_abord_la_surface():
    """Banc du 27/11 (qwen3:14b) : avec deux appels proposés, le modèle ne faisait que le moins utile (3000 m²
    partout, sans Sfax). Le conseil propose un seul appel, dans l'ordre d'élargissement du plan par règles."""
    from afifa.graphe.pipeline import Afifa
    conseil = Afifa._conseil_elargir({"governorate": "Sfax", "min_area_m2": 3000, "limit": 5})
    assert conseil.count("search_zones(") == 1
    assert 'search_zones({"governorate": "Sfax", "limit": 5})' in conseil
    assert "zones de Sfax" in conseil and "diffère" in conseil
    conseil = Afifa._conseil_elargir({"governorate": "Sfax", "activity": "textile", "limit": 5})
    assert 'search_zones({"governorate": "Sfax", "limit": 5})' in conseil
    assert Afifa._conseil_elargir({"governorate": "Sfax", "limit": 5}) == ""
