"""B13 : relie le calcul aux faits, au dialogue et au contrat de réponse."""
from __future__ import annotations

import re

from afifa.graphe import regles
from afifa.graphe.langue import NOMS_LANGUES
from afifa.traitement.score import calculer
from commun.llm.garde_arguments import normaliser, _dans

GENERIQUE = "factory_generic"
GOUVERNORATS = {normaliser(v) for nom, variantes in regles.GOUVERNORATS.items() for v in [nom, *variantes]}


def arguments_score(message, vocabulaire):
    """Qualification explicite d'un projet ; une simple recherche/proximité garde son fil."""
    if vocabulaire is None:
        return None
    texte = normaliser(message)
    explicite = re.search(r'\b(score|compatibilite|implantation|implanter|installer|bauen|errichten|ansiedeln|'
                          r'kurmak|kurabilir\w*|kurmayi)\b', texte)                       # B17 : de et tr aussi
    projet = re.search(r'\b(usine|projet|unite|factory|plant|masna3|projekt|proje|tesis)\b|fabri[kq]|مصنع|مشروع',
                       texte)
    if not explicite and (not projet or re.search(r'\b(pres|near|terrain|lot)\b', texte)):
        return None
    # « plastic factory » : l'activité précise (plastique) passe avant l'usine en général (factory_generic)
    precises = [l for a in vocabulaire.activites if a.code != GENERIQUE for l in a.libelles
                if normaliser(l).strip() and _dans(normaliser(l).strip(), texte)]
    precises += [a.canonique for a in vocabulaire.activites if a.code != GENERIQUE and a.canonique   # B17
                 for l in a.synonymes if normaliser(l).strip() and _dans(normaliser(l).strip(), texte)]
    activite = max(precises, key=len) if precises else regles.activite(message, vocabulaire)
    if not activite:
        return None
    # Un gouvernorat (« une tannerie à Sfax ») appelle une liste de zones (search_zones), pas le score d'un lieu :
    # on ne note qu'une zone ou une ville précise (« Carthage », « Sidi Salem »). Une zone qui porte le nom de son
    # gouvernorat (GAFSA, ZAGHOUAN…) est lue comme le gouvernorat.
    zones = [(len(n), z.code) for z in vocabulaire.zones for n in z.noms
             if len(n) >= 3 and normaliser(n) not in GOUVERNORATS and _dans(normaliser(n), texte)]
    lieux = [(len(n), l.cle) for l in vocabulaire.lieux for n in [l.cle, *l.noms, *l.synonymes]
             if len(n) >= 3 and normaliser(l.cle) not in GOUVERNORATS and _dans(normaliser(n), texte)]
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

SANS_LOT = {
    'fr': "Cette zone n'a aucun lot libre aujourd'hui ; voici des zones avec des lots libres, à confirmer auprès de l’AFI :",
    'en': 'This zone has no free plot today; here are zones with free plots, to confirm with AFI:',
    'ar': 'لا توجد مقاسم شاغرة في هذه المنطقة اليوم؛ هذه مناطق فيها مقاسم شاغرة، للتثبت لدى الوكالة:',
}


def langue_du_detail(tour):
    """La langue du détail chiffré : celle du visiteur si elle est écrite (fr, en, ar) ; l'arabe pour toute réponse
    en lettres arabes (le tunisien en lettres arabes était refusé par le contrôle d'écriture, campagne du 28/11) ;
    sinon le français."""
    if tour.langue.ecriture == 'arabe':
        return 'ar'
    return tour.langue.code if tour.langue.code in LIBELLES else 'fr'


def gabarit_score(tour):
    q = tour.qualification
    if not q or not q['score']:
        return ''
    s = q['score']
    t = LIBELLES[langue_du_detail(tour)]
    code = s['cible']['code_zone']
    cible = '{' + tour.table.balise_de('zone:' + str(code)) + '}' if code else s['cible']['nom'] or ''
    lignes = [f"{cible} — {t[0]} : {{{s['fait']}}} {t[1]} {{{s['fait_sur']}}}. {t[2]}"]
    for c in s['criteres']:
        nom, explication = texte_critere(c, langue_du_detail(tour))
        lignes.append(f"{cible} — {nom} : {{{c['faits'][0]}}} {t[1]} {{{c['fait_max']}}} ; {explication}.")
    if q['alternatives']:
        lignes.append(SANS_LOT[langue_du_detail(tour)] if s.get('sans_lot_libre') else t[3])
    for a in q['alternatives']:
        z = '{' + tour.table.balise_de('zone:' + a['code_zone']) + '}'
        raison = t[4] + '; ' + t[5] if a['regional_dev'] else t[5]
        lignes.append(f"- {z} : {{{a['fait']}}} {t[1]} {{{a['detail']['fait_sur']}}} ; {raison}.")
    return '\n'.join(lignes)


LIGNE_DE_ZONE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s.*\{Z\d+\}")


def assembler(gabarit, tour):
    """Texte du modèle + synthèse chiffrée du code. Le modèle recopie parfois la liste des zones (vu en arabe le
    28/11) : ses lignes de liste qui citent une zone sont retirées, la liste du code les donne déjà."""
    texte = "\n".join(l for l in (gabarit or "").splitlines() if not LIGNE_DE_ZONE.match(l)).strip()
    return (texte + "\n\n" if texte else "") + gabarit_score(tour)


def intro_tunisienne(tour, textes):
    """B10-tn : Qwen n'écrit pas le tunisien ; l'introduction du score est une phrase du lexique, dans l'écriture
    du visiteur (commun/langue/tunisien.yaml). Le détail chiffré qui suit reste en français."""
    q = tour.qualification
    s = q['score']
    code = s['cible']['code_zone']
    lieu = '{' + tour.table.balise_de('zone:' + str(code)) + '}' if code else (s['cible']['nom'] or '')
    phrases = [textes['score_faible' if s['niveau'] == 'faible' else 'score_favorable'].replace('{L}', lieu),
               textes['score_avertissement']]
    if q['alternatives']:
        phrases.append(textes['score_pistes'])
    return ' '.join(phrases)


def contexte_score(tour):
    """Ce que le LLM reçoit pour écrire 2 ou 3 phrases : le niveau en mots, les raisons, les balises des zones.
    Aucun chiffre (mesure du 28/11 : avec les étiquettes du détail, le 14B recopiait tout en 20 s, ou écrivait le
    score d'une zone sans sa balise et se faisait refuser) ; le code ajoute la synthèse chiffrée sous son texte."""
    q = tour.qualification
    s = q['score']
    code = s['cible']['code_zone']
    cible = '{' + tour.table.balise_de('zone:' + str(code)) + '}' if code else (s['cible']['nom'] or '')
    niveau = ('faible, sous le seuil où Afifa propose d\'autres zones' if s['niveau'] == 'faible'
              else 'favorable, mais partiel et sans valeur d\'autorisation')
    connus = '; '.join(c['explication'] for c in s['criteres'] if c['etat'] == 'connu')
    inconnus = ', '.join(NOMS['fr'][CODES.index(c['code'])].lower() for c in s['criteres'] if c['etat'] == 'inconnu')
    note = f" Note de la plateforme sur ce lieu (donnée) : {s['cible']['note']}." if s['cible'].get('note') else ''
    if s.get('eliminatoire'):
        niveau += (". L'activité est INTERDITE dans cette zone par son cahier des charges (critère éliminatoire) : "
                   "dis-le clairement dès la première phrase, sans l'adoucir")
    if s.get('sans_lot_libre'):
        niveau += (". Cette zone n'a aucun lot libre aujourd'hui : dis-le clairement, puis oriente vers les zones "
                   "proposées, qui ont des lots libres")
    zones = ', '.join('{' + tour.table.balise_de('zone:' + a['code_zone']) + '}'
                      + (' (développement régional)' if a['regional_dev'] else '') for a in q['alternatives'])
    return (f"Le code a calculé un score indicatif de compatibilité pour {cible} : niveau {niveau}. "
            f"Critères connus : {connus or 'aucun'}. Critères inconnus, sans points : {inconnus or 'aucun'}.{note}"
            + (f"\nZones de l'AFI mieux notées, avec des lots libres : {zones}." if zones else '')
            + "\nÉcris 2 ou 3 phrases courtes et bienveillantes, sans liste et sans aucun chiffre : dis pourquoi ce "
              "lieu convient ou non et ce qui reste inconnu" + (", puis invite à regarder les zones proposées"
                                                              if zones else "")
            + ". Le code ajoute sous ton texte le score, le détail de chaque critère et la liste des zones : ne les "
              "recopie pas. Ne garantis ni autorisation ni aide."
            # Campagne du 28/11 : en allemand, l'explication du score revenait en français (consigne en français)
            + f" Écris en {NOMS_LANGUES.get(tour.langue.code, 'français')}, la langue du visiteur.")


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
