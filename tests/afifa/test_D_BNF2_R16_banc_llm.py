"""D-BNF2, Q20, R16 : outils/banc_llm.py compare les modèles sur le choix des outils et la vitesse.

Le banc rejoue le premier choix d'outils de chaque question du jeu de test avec chaque variante (modèle,
réflexion activée ou non), puis le fil complet ; il note le bon outil, les bons critères, aucun critère inventé,
et mesure les temps. Les modèles comparés sont lus dans config/moteurs.yaml (llm.candidats_banc), jamais écrits
dans le code (D-BNF10).
"""
from commun.config import charger_config
from commun.llm.factice import OllamaFactice, outils, texte
from commun.llm.modeles import AppelOutil, DecisionOutils
from outils.banc_llm import Variante, banc, noter_decision, rapport_banc, variantes
from outils.mesurer import charger_jeu

CONFIG = charger_config(env={})


def _q(ident):
    return next(q for q in charger_jeu() if q.id == ident)


def _decision(*appels):
    return DecisionOutils(tache="t", source="llm", appels=[AppelOutil(nom=n, arguments=a) for n, a in appels])


def test_les_candidats_du_banc_viennent_de_la_configuration():
    noms = [v.modele for v in variantes(CONFIG)]
    assert CONFIG.moteurs.llm.principal.modele in noms
    assert set(CONFIG.moteurs.llm.candidats_banc) <= set(noms)
    assert any(v.reflexion for v in variantes(CONFIG))                  # R16 : avec et sans réflexion


def test_un_bon_choix_d_outils_est_note_juste():
    note = noter_decision(_decision(("search_zones", {"governorate": "Sfax", "min_area_m2": 3000})),
                          _q("T-D-BF4-fr-recherche-01").attendu)
    assert note == {"outil": True, "criteres": True, "aucun_invente": True}


def test_un_critere_manquant_ou_invente_est_note_faux():
    attendu = _q("T-D-BF4-fr-recherche-02").attendu                     # Bizerte, sans activité ni surface
    assert not noter_decision(_decision(("search_zones", {"limit": 5})), attendu)["criteres"]
    assert not noter_decision(_decision(("search_zones", {"governorate": "bizerte", "activity": "usine"})),
                              attendu)["aucun_invente"]


def test_une_question_attendue_sans_outil_est_juste():
    note = noter_decision(_decision(("poser_question_a_choix", {"question": "?", "choix": ["a", "b"]})),
                          _q("T-D-BF5-fr-question-01").attendu)
    assert note["outil"] and note["aucun_invente"]


def test_le_banc_mesure_chaque_variante(fabriquer):
    modele = CONFIG.moteurs.llm.principal.modele
    faux = OllamaFactice({modele: [outils([("search_zones", {"governorate": "Sfax", "min_area_m2": 3000})])]})
    resultats = banc([_q("T-D-BF4-fr-recherche-01")], [Variante(modele=modele, reflexion=False)], CONFIG,
                     transport=faux.transport(), fil_complet=False)
    ligne = resultats[0]
    assert ligne.variante.modele == modele and ligne.outil == 1.0 and ligne.criteres == 1.0
    assert ligne.p50_ms >= 0
    assert modele in rapport_banc(resultats)
