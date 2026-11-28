"""B13 : relie le calcul aux faits, au dialogue et au contrat de réponse."""
from __future__ import annotations

import re

from afifa.graphe import regles
from afifa.traitement.score import calculer
from commun.llm.garde_arguments import normaliser, _dans


def arguments_score(message, vocabulaire):
    """Qualification explicite d'un projet ; une simple recherche/proximité garde son fil."""
    if vocabulaire is None:
        return None
    texte = normaliser(message)
    explicite = re.search(r'\b(score|compatibilite|implantation|implanter|installer)\b', texte)
    projet = re.search(r'\b(usine|projet|unite|factory|plant)\b|مصنع|مشروع', texte)
    if not explicite and (not projet or re.search(r'\b(pres|near|terrain|lot)\b', texte)):
        return None
    activite = regles.activite(message, vocabulaire)
    if not activite:
        return None
    zones = [(len(n), z.code) for z in vocabulaire.zones for n in z.noms
             if len(n) >= 3 and _dans(normaliser(n), texte)]
    lieux = [(len(n), l.cle) for l in vocabulaire.lieux for n in [l.cle, *l.noms]
             if len(n) >= 3 and _dans(normaliser(n), texte)]
    cible = {'code_zone':max(zones)[1]} if zones else {'place':max(lieux)[1]} if lieux else None
    return {'activity':activite, **cible, 'limit':50} if cible else None


def besoin_du_visiteur(tour):
    besoin = {}
    # Seulement le message courant : ne pas attribuer silencieusement un ancien budget à un nouveau projet.
    surface = regles.surface_m2(tour.requete.message, tour.langue.code)
    if surface:
        besoin['surface_m2'] = surface
    budget = re.search(r'(\d+(?:[.,]\d+)?)\s*(?:DT|TND|dinars?)\s*/\s*m[²2]', tour.requete.message, re.I)
    if budget:
        besoin['budget_m2'] = float(budget.group(1).replace(',', '.'))
    return besoin


def preparer(tour, enveloppe, config):
    resultat = calculer(enveloppe.data, config, besoin_du_visiteur(tour))
    score = resultat['score']
    if score is None:
        return None
    ids = set()
    def fait(valeur, libelle, chemin, entite=None):
        f = tour.table.deriver(enveloppe, valeur, libelle + ' (calcul indicatif du code)', chemin)
        f.entite = entite
        ids.add(f.id)
        return f.id
    def enrichir(s, chemin, entite=None):
        s['fait'] = fait(s['valeur'], 'score de compatibilité', chemin + '.valeur', entite)
        s['fait_sur'] = fait(s['sur'], 'barème config/score.yaml', chemin + '.sur', entite)
        for c in s['criteres']:
            c['faits'] = [fait(c['points'], 'points ' + c['code'], chemin + '.' + c['code'], entite)]
            c['fait_max'] = fait(c['max'], 'barème ' + c['code'], chemin + '.' + c['code'] + '.max', entite)
            c['faits'].append(c['fait_max'])
            for preuve in c['preuves']:
                preuve.update(source_id=enveloppe.sources[0].source_id,
                              date=enveloppe.sources[0].data_as_of or enveloppe.sources[0].last_success)
                for f in tour.table.faits:
                    if f.appel_id == enveloppe.appel_id and f.chemin == preuve['chemin']:
                        c['faits'].append(f.id)
                        ids.add(f.id)
    entite = 'zone:' + str(score['cible']['code_zone']) if score['cible']['code_zone'] else None
    enrichir(score, 'calcul.score', entite)
    for a in resultat['alternatives']:
        enrichir(a['detail'], 'calcul.alternatives.' + a['code_zone'], 'zone:' + a['code_zone'])
        a['fait'] = a['detail']['fait']
    resultat['faits'] = ids
    return resultat


LIBELLES = {
    'fr': ('Score indicatif partiel', 'sur', 'Critères inconnus sans points acquis ; ce score ne vaut pas autorisation.',
           'Pour votre projet, voici des pistes mieux notées avec des lots libres, à confirmer auprès de l’AFI :',
           'développement régional', 'compatibilité de l’activité à confirmer'),
    'en': ('Partial indicative score', 'out of', 'Unknown criteria earn no points; this score is not an authorization.',
           'Here are higher-scoring options with free plots, to confirm with AFI:',
           'regional development', 'activity compatibility to be confirmed'),
    'ar': ('تقييم استرشادي جزئي', 'من', 'المعايير غير المعروفة لا تمنح نقاطا. هذا التقييم ليس ترخيصا.',
           'هذه مناطق ذات تقييم أفضل ومقاسم شاغرة، للتثبت لدى الوكالة:',
           'تنمية جهوية', 'ملاءمة النشاط تستوجب التثبت'),
}


def gabarit_score(tour):
    q = tour.qualification
    if not q or not q['score']:
        return ''
    s = q['score']
    t = LIBELLES.get(tour.langue.code, LIBELLES['fr'])
    code = s['cible']['code_zone']
    cible = '{' + tour.table.balise_de('zone:' + str(code)) + '}' if code else s['cible']['nom'] or ''
    lignes = [f"{cible} — {t[0]} : {{{s['fait']}}} {t[1]} {{{s['fait_sur']}}}. {t[2]}"]
    for c in s['criteres']:
        nom, explication = texte_critere(c, tour.langue.code)
        lignes.append(f"{cible} — {nom} : {{{c['faits'][0]}}} {t[1]} {{{c['fait_max']}}} ; {explication}.")
    if q['alternatives']:
        lignes.append(t[3])
    for a in q['alternatives']:
        z = '{' + tour.table.balise_de('zone:' + a['code_zone']) + '}'
        raison = t[4] + '; ' + t[5] if a['regional_dev'] else t[5]
        lignes.append(f"- {z} : {{{a['fait']}}} {t[1]} {{{a['detail']['fait_sur']}}} ; {raison}.")
    return '\n'.join(lignes)


def contexte_score(tour):
    """Étiquettes du calcul pour le LLM ; pas les centaines de faits des candidates écartées."""
    q = tour.qualification
    s = q['score']
    cible = s['cible']['nom'] or s['cible']['code_zone']
    raisons = '; '.join(c['code'] + ': ' + c['explication'] for c in s['criteres'])
    return (f"Calcul du code pour {cible}. {raisons}. "
            "Explique avec bienveillance le score partiel et les inconnus. Ne garantis ni autorisation ni aide. "
            "Le code ajoutera cette synthèse chiffrée et les liens ; tu peux en expliquer le sens avec ces étiquettes :\n"
            + gabarit_score(tour) + '\n' + tour.table.pour_llm([f for f in tour.table.faits if f.id in q['faits']]))


NOMS = {
    'fr': ('Activité', 'Nature du lieu', 'Surface', 'Accès', 'Développement régional', 'Prix'),
    'en': ('Activity', 'Place type', 'Area', 'Access', 'Regional development', 'Price'),
    'ar': ('النشاط', 'طبيعة الموقع', 'المساحة', 'الوصول', 'التنمية الجهوية', 'السعر'),
}
CODES = ('activite_permise', 'nature_du_lieu', 'surface', 'acces_demande', 'aides', 'prix')


def texte_critere(c, langue):
    langue = langue if langue in NOMS else 'fr'
    nom = NOMS[langue][CODES.index(c['code'])]
    if langue == 'fr':
        return nom, c['explication']
    if c['etat'] == 'inconnu':
        return nom, 'Data or project requirement unknown' if langue == 'en' else 'المعطيات أو حاجة المشروع غير معروفة'
    if c['code'] == 'nature_du_lieu':
        return nom, (('AFI industrial zone' if c['points'] else 'Non-industrial place') if langue == 'en'
                     else ('منطقة صناعية للوكالة' if c['points'] else 'موقع غير صناعي'))
    if c['code'] == 'activite_permise':
        return nom, (('No ban found in the available specification; AFI confirmation required' if c['points']
                      else 'Ban reported in the zone specification; check the article') if langue == 'en'
                     else ('لم يرصد منع في الكراس المتوفر؛ يلزم التثبت لدى الوكالة' if c['points']
                           else 'يشير الكراس إلى منع النشاط؛ يجب التثبت من الفصل'))
    return nom, ('Calculated from tool data and stated project requirements' if langue == 'en'
                 else 'حساب انطلاقا من بيانات الأداة وحاجات المشروع المذكورة')
