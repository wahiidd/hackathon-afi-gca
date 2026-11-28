"""Corrections trouvées par la campagne du 28/11 (docs/campagne_afifa.md, note Point_avancement_28-11.html).

- le score en tunisien écrit en lettres arabes était refusé à chaque fois (détail en français) ;
- Mghira, sans aucun lot libre, recevait 55/100 « favorable » sans autre zone proposée ;
- une interdiction du cahier de zone était dite de façon vague par le modèle ;
- une note de la plateforme destinée à l'agent (« call zone_rules for the article ») était montrée au visiteur.
"""
from afifa.communication.contrat import RequeteChat
from commun.llm.factice import outils, texte
from tests.afifa.conftest import PRINCIPAL


def test_le_score_en_tunisien_en_lettres_arabes_passe_le_controle_d_ecriture(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte('قرطاج موش منطقة صناعية.')]})
    r, t = afifa.repondre_et_tracer(RequeteChat(message='نحب نعمل مصنع بلاستيك في قرطاج'))
    assert (r.langue.code, r.langue.ecriture) == ('tn', 'arabe')
    assert r.source != 'sans_ia' and r.verification.ok and r.score['valeur'] == 0
    assert 'Score indicatif' not in r.message and 'تقييم استرشادي جزئي' in r.message
    assert not any("arabe" in m for rejet in t.rejets for m in rejet)


def test_une_zone_sans_lot_libre_appelle_la_reorientation(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [texte("Cette zone convient, mais elle n'a pas de lot libre.")]})
    r = afifa.repondre(RequeteChat(message='Je veux implanter une usine de plastique à Mghira', lang='fr'))
    assert r.score['sans_lot_libre'] is True and r.alternatives
    assert "aucun lot libre aujourd'hui" in r.message
    consigne = [m for m in faux.requetes[0]['messages'] if m['role'] == 'tool'][-1]['content']
    assert "aucun lot libre aujourd'hui" in consigne


def test_une_interdiction_est_dite_clairement_dans_la_consigne(fabriquer, table_attendue):
    z = "{" + table_attendue("score_inputs_korba_tannerie").balise_de("zone:932112") + "}"
    afifa, faux = fabriquer({PRINCIPAL: [texte(f"La tannerie est interdite dans {z} par son cahier des charges.")]})
    r = afifa.repondre(RequeteChat(message='Projet de tannerie à Korba', lang='fr'))
    assert r.score['eliminatoire'] and r.score['valeur'] == 0 and len(r.alternatives) == 3
    assert r.source == 'llm' and 'interdite' in r.message      # le verdict de score_inputs autorise « interdite »
    consigne = [m for m in faux.requetes[0]['messages'] if m['role'] == 'tool'][-1]['content']
    assert 'INTERDITE' in consigne


def test_une_note_pour_l_agent_n_est_jamais_montree_au_visiteur(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", {"activity": "usine plastique", "near": "Carthage",
                                                                   "limit": 2})]), texte("Voici.")]})
    r = afifa.repondre(RequeteChat(message="Une usine plastique près de Carthage ?", lang="fr"))
    assert not any("zone_rules" in n for n in r.notes)
    assert r.source == "llm" and r.verification.ok        # le vérificateur n'exige pas la consigne pour l'agent
    resultat = [m for m in faux.requetes[1]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "Consigne de l'outil (pour toi, ne la répète pas au visiteur) : activity_check" in resultat


def test_un_nom_d_outil_ecrit_pour_le_visiteur_est_refuse(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"activity": "usine plastique", "near": "Carthage",
                                                               "limit": 2})]),
                                      texte("Pour vérifier les interdictions, appelez `zone_rules`."),
                                      texte("Voici les zones proches de Carthage.")]})
    r, t = afifa.repondre_et_tracer(RequeteChat(message="Une usine plastique près de Carthage ?", lang="fr"))
    assert any("nom d'outil" in m for rejet in t.rejets for m in rejet)
    assert "zone_rules" not in r.message
