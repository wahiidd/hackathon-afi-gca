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


# ---- Reprise du 28/11 (Claude Code, après Codex) : déclencheur, consigne, assemblage

@pytest.mark.parametrize('message', ['Puis-je installer une tannerie à Sfax ?', 'Implanter une tannerie à Gafsa',
                                     'rani n7awes 3la ardh f Bizerte bach nbni usine',
                                     'مشروع معصرة زيتون في صفاقس، ما هي المناطق المناسبة؟'])
def test_un_gouvernorat_garde_la_recherche_de_zones(message, vocabulaire):
    """« Une tannerie à Sfax » attend une liste de zones (search_zones, B15 Sami), pas le score d'une ville ;
    GAFSA est aussi le nom d'une zone : lu comme le gouvernorat."""
    from afifa.traitement.qualification import arguments_score
    assert arguments_score(message, vocabulaire) is None


@pytest.mark.parametrize('message, activite', [('Usine de plastique à Carthage', 'plastique'),
                                               ('plastic factory in Carthage', 'plastic'),
                                               ('مصنع بلاستيك في قرطاج', 'بلاستيك'),
                                               ('nheb na3mel masna3 blastik f Carthage', 'blastik')])
def test_carthage_est_note_avec_l_activite_precise(message, activite, vocabulaire):
    from afifa.traitement.qualification import arguments_score
    assert arguments_score(message, vocabulaire) == {'activity': activite, 'place': 'Carthage', 'limit': 50}


def test_aucun_message_des_etudes_n_est_detourne_vers_le_score(racine, vocabulaire):
    """Les 167 messages des études et du jeu de test gardent leur fil (aucun ne nomme une ville + un projet)."""
    import yaml
    from afifa.traitement.qualification import arguments_score
    messages = set()

    def parcourir(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ('message', 'question') and isinstance(v, str):
                    messages.add(v)
                else:
                    parcourir(v)
        elif isinstance(x, list):
            for v in x:
                parcourir(v)
    for p in [*(racine / 'tests' / 'jeu_test').rglob('*'), racine / 'docs' / 'etude_comportement.json',
              racine / 'docs' / 'etude_conversations.json']:
        if p.suffix == '.json':
            parcourir(json.loads(p.read_text(encoding='utf-8')))
        elif p.suffix in ('.yaml', '.yml'):
            parcourir(yaml.safe_load(p.read_text(encoding='utf-8')))
    assert len(messages) > 100
    assert [m for m in messages if arguments_score(m, vocabulaire)] == []


def test_un_statut_regional_absent_est_dit_inconnu():
    d = donnees(zone(regional_dev=None))
    aides = next(c for c in calcul(d)['score']['criteres'] if c['code'] == 'aides')
    assert aides['etat'] == 'inconnu' and 'inconnu' in aides['explication']


def test_la_consigne_ne_donne_pas_le_detail_a_recopier(fabriquer):
    """Mesure du 28/11 : avec le détail dans la consigne, le 14B le recopiait (réponse en double, 20 s)."""
    from commun.llm.factice import texte
    from tests.afifa.conftest import PRINCIPAL
    from afifa.communication.contrat import RequeteChat
    afifa, faux = fabriquer({PRINCIPAL: [texte('Carthage est un site résidentiel.')]})
    afifa.repondre(RequeteChat(message='Une usine plastique à Carthage', lang='fr'))
    consigne = [m for m in faux.requetes[0]['messages'] if m['role'] == 'tool'][-1]['content']
    assert 'Nature du lieu :' not in consigne and 'UNESCO' in consigne and 'sans liste' in consigne
    assert '{F' not in consigne and 'niveau faible' in consigne


def test_la_liste_recopiee_par_le_modele_est_retiree(fabriquer, table_attendue):
    """Vu en arabe le 28/11 : le modèle refait la liste des zones ; seule celle du code reste."""
    from commun.llm.factice import texte
    from tests.afifa.conftest import PRINCIPAL
    from afifa.communication.contrat import RequeteChat
    t = table_attendue('score_inputs_carthage')
    afifa, _ = fabriquer({PRINCIPAL: [texte('هناك مناطق أخرى:\n- {Z1}\n- {Z2}\nيمكنك الاطلاع عليها.')]})
    r = afifa.repondre(RequeteChat(message='مصنع بلاستيك في قرطاج', lang='ar'))
    assert r.verification.ok and 'هناك مناطق أخرى' in r.message
    for a in r.alternatives:
        assert r.message.count(f"[[ZONE:{a['code_zone']}:") == 1


def test_en_tunisien_l_introduction_vient_du_lexique(fabriquer):
    """B10-tn : le modèle n'écrit pas le tunisien ; avant, la réponse redemandait l'activité et le lieu."""
    from commun.langue.tunisien import textes
    from commun.llm.factice import texte
    from tests.afifa.conftest import PRINCIPAL
    from afifa.communication.contrat import RequeteChat
    afifa, _ = fabriquer({PRINCIPAL: [texte('Carthage mouch zone industrielle.')]})
    r = afifa.repondre(RequeteChat(message='nheb na3mel masna3 blastik f Carthage', lang='auto'))
    t = textes('arabizi')
    assert r.langue.code == 'tn' and r.verification.ok and r.score['valeur'] == 0
    assert r.message.startswith(t['score_faible'].replace('{L}', 'Carthage'))
    assert t['question'] not in r.message and len(r.alternatives) == 3
