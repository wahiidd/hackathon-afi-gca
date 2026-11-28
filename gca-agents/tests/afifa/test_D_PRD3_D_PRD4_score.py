"""Score explicable, inconnus sans points et alternatives issues des outils."""
import copy
import json
import pytest
from commun.config import charger_config

CONFIG = charger_config(env={}).score


def calcul(data, **besoin):
    from afifa.traitement.score import calculer
    return calculer(data, CONFIG, besoin)


def zone(**kw):
    return {'code_zone':'931208', 'name_fr':'Zone test', 'has_zone_spec':True, 'banned':False,
            'regional_dev':True, 'lots_available':2, 'largest_available_m2':2000, 'price_m2':100, **kw}


def donnees(z=None):
    z=z or zone()
    return {'activity':{'code':'plastics'}, 'place':{'code_zone':z['code_zone'], 'is_afi_zone':True,
            'industrial_ok':True}, 'candidates':[z]}


def test_inconnus_aucun_point_et_score_partiel():
    r=calcul(donnees(zone(has_zone_spec=False, price_m2=None)))['score']
    cs={c['code']:c for c in r['criteres']}
    assert r['valeur']==30 and r['partiel']
    assert cs['activite_permise']['etat']=='inconnu' and cs['activite_permise']['points']==0
    assert cs['surface']['etat']=='inconnu' and cs['prix']['etat']=='inconnu'


def test_interdiction_eliminatoire():
    r=calcul(donnees(zone(banned=True, ban_rule='zone-ban', ban_article='art-5')),
             surface_m2=1000, budget_m2=120)['score']
    assert r['valeur']==0 and r['eliminatoire']


def test_surface_prorata_budget_et_preuves():
    r=calcul(donnees(),surface_m2=4000,budget_m2=120)['score']
    cs={c['code']:c for c in r['criteres']}
    assert cs['surface']['points']==10 and cs['prix']['points']==5
    assert r['valeur']==75 and r['sur']==100
    assert all(c['preuves'] for c in r['criteres'] if c['etat']!='inconnu')


@pytest.mark.parametrize('surface', [1, 2000, 4000, 10**9])
def test_bornes_et_fonction_pure(surface):
    d=donnees(); avant=copy.deepcopy(d)
    r=calcul(d,surface_m2=surface)['score']
    assert 0 <= r['valeur'] <= 100 and d==avant


def test_pas_de_score_pour_un_lieu_non_resolu():
    d=donnees(); d['place']=None
    assert calcul(d)=={'score':None,'alternatives':[]}


def test_pas_de_ban_si_activite_non_resolue():
    d=donnees();d['activity']=None
    assert calcul(d)=={'score':None,'alternatives':[]}


def test_alternatives_mieux_notees_disponibles_non_eliminatoires_avec_regionale():
    d=donnees();d['place']={'name_fr':'Carthage','industrial_ok':False,'is_afi_zone':False}
    d['candidates']=[zone(code_zone=str(i),regional_dev=False) for i in range(4)]
    d['candidates'] += [zone(code_zone='region', has_zone_spec=False),zone(code_zone='ban',banned=True),
                        zone(code_zone='vide',lots_available=0)]
    r=calcul(d)
    assert r['score']['valeur']==0 and len(r['alternatives'])==3
    assert any(z['code_zone']=='region' for z in r['alternatives'])
    assert all(z['score']>0 and z['code_zone'] not in ('ban','vide') for z in r['alternatives'])


def test_pas_d_alternatives_fabriquees_si_candidats_absents():
    d=donnees();d['candidates']=[]
    assert calcul(d)['alternatives']==[]


def test_scenario_reel_enregistre_carthage(racine):
    d=json.loads((racine/'tests/fixtures/plateforme/score_inputs_carthage.json').read_text(encoding='utf-8'))['reponse']['data']
    r=calcul(d)
    assert r['score']['valeur'] < CONFIG.seuil_reorientation
    assert len(r['alternatives'])==3
    assert any(z['regional_dev'] for z in r['alternatives'])


def test_fil_carthage_score_faits_alternatives_et_carte(fabriquer):
    from commun.llm.factice import outils, texte
    from tests.afifa.conftest import PRINCIPAL
    from afifa.communication.contrat import RequeteChat
    afifa, _ = fabriquer({PRINCIPAL:[outils([('score_inputs',{'activity':'usine plastique','place':'Carthage','limit':50})]),
                                    texte('Voici une comparaison indicative.') ]})
    r = afifa.repondre(RequeteChat(message='Compare pour une activité usine plastique près de Carthage',lang='fr'))
    assert r.verification.ok and r.score and r.score['valeur']==0
    assert r.intention=='qualification_projet'
    assert len(r.alternatives)==3 and any(a['regional_dev'] for a in r.alternatives)
    ids={f.id for f in r.faits}
    assert r.score['fait'] in ids
    assert all(c['faits'] and set(c['faits']) <= ids for c in r.score['criteres'])
    assert all(a['fait'] in ids for a in r.alternatives)
    assert len(r.etapes)==3
    assert '0' in r.message and 'partiel' in r.message.lower()
    assert all(a['code_zone'] in r.message for a in r.alternatives)


def test_score_sans_ia_et_lieu_non_invente(fabriquer):
    from afifa.communication.contrat import RequeteChat
    afifa, _ = fabriquer({})
    r = afifa.repondre(RequeteChat(message='Une usine plastique à Carthage',lang='fr'))
    assert r.source=='sans_ia' and r.score and r.verification.ok
    assert len(r.alternatives)==3


def test_un_score_invente_par_le_modele_est_refuse(fabriquer):
    from commun.llm.factice import outils, texte
    from tests.afifa.conftest import PRINCIPAL
    from afifa.communication.contrat import RequeteChat
    afifa, _ = fabriquer({PRINCIPAL:[texte('Score : 99 sur 100.'), texte('Score : 99 sur 100.')]})
    r,t = afifa.repondre_et_tracer(RequeteChat(message='Une usine plastique à Carthage',lang='fr'))
    assert r.score['valeur']==0 and '99' not in r.message and t.rejets


def test_une_recherche_simple_ne_declenche_pas_de_score(fabriquer):
    from commun.llm.factice import texte
    from tests.afifa.conftest import PRINCIPAL
    from afifa.communication.contrat import RequeteChat
    afifa,_=fabriquer({PRINCIPAL:[texte('Bonjour !')]})
    assert afifa.repondre(RequeteChat(message='Bonjour')).score is None
