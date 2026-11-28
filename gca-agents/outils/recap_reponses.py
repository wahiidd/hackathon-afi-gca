"""Génère « Notes explicatives/Recap_reponses_Afifa.html » à partir des JSON des campagnes (D-LIV3) : chiffres calculés, pas recopiés.

    python -m outils.recap_reponses      # après outils/campagne_grille.py (langues et grille)
"""
import html
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
DOCS = RACINE / "gca-agents" / "docs"
GUIDE = (RACINE / "Notes explicatives" / "Guide_Walid_backend.html").read_text(encoding="utf-8")
STYLE = GUIDE[GUIDE.index("<style>"):GUIDE.index("</style>") + len("</style>")]
SORTIE = RACINE / "Notes explicatives" / "Recap_reponses_Afifa.html"
sys.path.insert(0, str(RACINE / "gca-agents"))
from commun.config import charger_config  # noqa: E402
MODELE = charger_config(env={}).moteurs.llm.principal.modele

L = json.loads((DOCS / "campagne_langues.json").read_text(encoding="utf-8"))
P1 = json.loads((DOCS / "campagne_langues_passe1.json").read_text(encoding="utf-8"))
G = json.loads((DOCS / "campagne_grille.json").read_text(encoding="utf-8"))
C = json.loads((DOCS / "campagne_conversation.json").read_text(encoding="utf-8")) \
    if (DOCS / "campagne_conversation.json").exists() else []
NOMS = {"fr": "Français", "en": "Anglais", "ar": "Arabe standard", "tn": "Tunisien (arabizi)", "tn-ar": "Tunisien (lettres arabes)",
        "dz": "Algérien", "ly": "Libyen", "de": "Allemand", "tr": "Turc"}
CAS = {"recherche": "Recherche + précisions", "reference": "« La moins chère ? »", "tableau": "Tableau", "graphique": "Graphique",
       "perimetre": "Hors domaine (2x + 5 = 15)", "service": "Service (papier pour le prêt)", "correction": "Correction (« plutôt Gabès »)"}
e = html.escape
import re
BALISE = re.compile(r"\[\[(ZONE|LOT|CHOIX|PDF):([^\]]*)\]\]")


def rendre(texte):
    """Comme le front : une zone ou un lot par son nom, un choix comme un bouton ; jamais la balise brute."""
    def un(m):
        sorte, corps = m.group(1), m.group(2)
        if sorte == "CHOIX":
            return f"<span class='bouton'>{e(corps)}</span>"
        if sorte == "PDF":
            return "<span class='zone'>document</span>"
        nom = corps.split(":", 1)[1] if ":" in corps else corps
        return f"<span class='zone'>{e(nom)}</span>"
    texte = re.sub(r"\[\[[^\]]*$", "…", texte)                        # une balise coupée par l'extrait
    morceaux, fin = [], 0
    for m in BALISE.finditer(texte):
        morceaux += [e(texte[fin:m.start()]), un(m)]
        fin = m.end()
    return "".join(morceaux) + e(texte[fin:])


def p(vals, q):
    vals = sorted(vals)
    return vals[min(len(vals) - 1, int(round(q * (len(vals) - 1))))] if vals else 0


def pct(a, b):
    return f"{100 * a / b:.0f} %" if b else "—"


def classe(a, b):
    return "ok" if a == b else ("wa" if a / b >= 0.9 else "ko")


total, ok = len(L), sum(t["reussi"] for t in L)
llm = [t["duree_s"] for t in L if t["source"] in ("llm", "llm_secours")]
code = [t["duree_s"] for t in L if t["source"] == "base_connaissances"]
sources = Counter(t["source"] for t in L)
langue_ok = sum(1 for t in L if not any("lettres" in x or "réponse en français" in x for x in t["ecarts"]))

# par langue
lignes_l = []
barres = []
for k, nom in NOMS.items():
    ts = [t for t in L if t["langue_session"] == k]
    if not ts:
        continue
    r = sum(t["reussi"] for t in ts)
    d = [t["duree_s"] for t in ts if t["source"] in ("llm", "llm_secours", "sans_ia")]
    src = Counter(t["source"] for t in ts)
    det = sum(1 for t in ts if not any(x.startswith("langue ") for x in t["ecarts"]))
    lignes_l.append(f"<tr><td>{nom}</td><td class='n {classe(r, len(ts))}'>{r}/{len(ts)}</td><td class='n'>{det}/{len(ts)}</td>"
                    f"<td class='n'>{statistics.median(d):.1f} s</td><td class='n'>{p(d, .95):.1f} s</td>"
                    f"<td class='n'>{src.get('llm', 0) + src.get('llm_secours', 0)}</td><td class='n'>{src.get('base_connaissances', 0)}</td>"
                    f"<td class='n'>{src.get('sans_ia', 0)}</td></tr>")
    barres.append((nom, r / len(ts)))

# par cas
lignes_c = []
for c, nom in CAS.items():
    ts = [t for t in L if t["critere"] == c]
    r = sum(t["reussi"] for t in ts)
    d = [t["duree_s"] for t in ts]
    lignes_c.append(f"<tr><td>{nom}</td><td class='n {classe(r, len(ts))}'>{r}/{len(ts)}</td><td class='n'>{statistics.median(d):.1f} s</td>"
                    f"<td class='n'>{max(d):.1f} s</td></tr>")

# grille
lignes_g = []
noms_g = {"intention": "Compréhension de l'intention", "multilingue": "Compréhension multilingue", "semantique": "Compréhension sémantique",
          "adaptation": "Adaptation de la réponse", "fluidite": "Fluidité conversationnelle", "qualite": "Qualité des réponses",
          "perimetre": "Respect du périmètre", "ia": "Exploitation des technologies IA"}
for c, nom in noms_g.items():
    ts = [t for t in G if t["critere"] == c]
    r = sum(t["reussi"] for t in ts)
    lignes_g.append(f"<tr><td>{nom}</td><td class='n'>{len({t['session'] for t in ts})}</td><td class='n {classe(r, len(ts))}'>{r}/{len(ts)}</td>"
                    f"<td class='n'>{statistics.mean([t['duree_s'] for t in ts]):.1f} s</td></tr>")
g_ok = sum(t["reussi"] for t in G)

# échecs
echecs = [t for t in L + G + C if not t["reussi"]]
lignes_e = "".join(f"<tr><td>{e(t['session'])} · essai {t.get('essai', 1)} · tour {t['tour']}</td><td>{e(t['message'])}</td>"
                   f"<td>{e('; '.join(t['ecarts']))}</td></tr>" for t in echecs) or "<tr><td colspan='3'>Aucun</td></tr>"

# exemples : premier essai de la recherche, et la comparaison, dans chaque langue
ex = []
for k, nom in NOMS.items():
    for c in ("recherche", "reference"):
        t = next((t for t in L if t["langue_session"] == k and t["critere"] == c and t.get("essai") == 1 and t["tour"] == (1 if c == "recherche" else 2)), None)
        if t:
            rep = t["reponse"].split("Agence Foncière Industrielle :")[0].strip()
            ex.append(f"<tr><td>{nom}</td><td dir='auto'>{e(t['message'])}</td><td dir='auto' class='rep'>{rendre(rep[:420])}</td>"
                      f"<td class='n'>{t['duree_s']} s<br><span class='muted'>{t['source']}</span></td></tr>")

p1_ok = sum(t["reussi"] for t in P1)

# conversation, hors domaine et recommandations (budget, coût)
CAS_C = {"conversation": "Salutation, « qui es-tu », merci", "perimetre": "Calcul et culture générale refusés",
         "recommandation": "Recherche, estimation du coût, budget"}
lignes_conv = []
for k, nom in NOMS.items():
    ts = [t for t in C if t["langue_session"] == k]
    if ts:
        cellules = []
        for c in CAS_C:
            x = [t for t in ts if t["critere"] == c]
            r = sum(t["reussi"] for t in x)
            cellules.append(f"<td class='n {classe(r, len(x)) if x else ''}'>{r}/{len(x)}</td>")
        lignes_conv.append(f"<tr><td>{nom}</td>{''.join(cellules)}</tr>")
c_ok = sum(t["reussi"] for t in C)
ex_c = []
for sess, tour_ in (("fr-accueil", 1), ("fr-hors", 1), ("fr-conseil", 2), ("fr-conseil", 3), ("ar-conseil", 3), ("de-accueil", 1)):
    t = next((t for t in C if t["session"] == sess and t["tour"] == tour_ and t.get("essai") == 1), None)
    if t:
        rep = t["reponse"].split("Agence Foncière Industrielle :")[0].strip()
        ex_c.append(f"<tr><td dir='auto'>{e(t['message'])}</td><td dir='auto' class='rep'>{rendre(rep[:700])}</td>"
                    f"<td class='n'>{t['duree_s']} s</td></tr>")
section_conv = "" if not C else f"""
<h2><span class="num">3 bis</span>Conversation, périmètre et recommandations</h2>
<p>Salutations et « qui es-tu » dans les 8 langues, calculs et questions de culture générale refusés, puis un parcours complet :
recherche, estimation du coût d'une surface, budget, merci. Deux essais par langue : <b>{c_ok}/{len(C)}</b> tours réussis.
Les réponses de conversation, d'estimation et de budget sont écrites par le code (moins de 0,2 s) ; le coût est un fait dérivé
des outils (prix du m² × surface), présenté comme une estimation.</p>
<div class="tw"><table><tr><th>Langue</th>{''.join(f"<th class='n'>{v}</th>" for v in CAS_C.values())}</tr>{''.join(lignes_conv)}</table></div>
<div class="tw"><table><tr><th>Question</th><th>Réponse d'Afifa</th><th class="n">Temps</th></tr>{''.join(ex_c)}</table></div>"""

# graphique en barres (SVG) du taux de réussite par langue
h = 26
svg = [f'<svg viewBox="0 0 620 {len(barres) * h + 20}" role="img" aria-label="Taux de réussite par langue">']
for i, (nom, taux) in enumerate(barres):
    y = 10 + i * h
    svg.append(f'<text class="s" x="0" y="{y + 15}">{e(nom)}</text><rect x="200" y="{y + 3}" width="{360 * taux:.0f}" height="16" '
               f'fill="{"#00751a" if taux == 1 else "#a86200"}" rx="3"/><text class="s" x="{208 + 360 * taux:.0f}" y="{y + 15}">{100 * taux:.0f} %</text>')
svg.append("</svg>")

corps = f"""<main>
<header class="cover">
  <div class="kicker">Afifa · récapitulatif des réponses · 28/11/2026</div>
  <h1>Afifa dans 9 variantes de langue : ce qu'elle répond, en chiffres</h1>
  <p class="lead">Les mêmes cas de la grille du jury rejoués en réel dans le français, l'anglais, l'arabe standard, le tunisien (arabizi et lettres arabes),
  l'algérien, le libyen, l'allemand et le turc, deux essais chacun ; puis la grille complète. Corrections faites entre les passes.</p>
  <p class="meta">API réelle d'Afifa, plateforme et Ollama ({MODELE}) locaux. Chiffres calculés depuis <code>gca-agents/docs/campagne_langues.json</code>
  et <code>campagne_grille.json</code> ; le détail tour par tour est dans les <code>.md</code> du même dossier.</p>
</header>

<div class="tiles">
  <div class="tile"><b>{ok}/{total}</b><span>tours réussis, 9 langues × 2 essais ({pct(ok, total)})</span></div>
  <div class="tile"><b>{g_ok}/{len(G)}</b><span>tours réussis sur la grille du jury</span></div>
  <div class="tile"><b>{statistics.median(llm):.1f} s</b><span>médiane d'une réponse rédigée par le modèle (p95 {p(llm, .95):.1f} s)</span></div>
  <div class="tile"><b>{langue_ok}/{total}</b><span>réponses dans la langue et l'écriture du visiteur</span></div>
</div>

<h2><span class="num">1</span>Par langue</h2>
<figure class="svgwrap">{''.join(svg)}<figcaption>Part des tours réussis par langue (contrôles automatiques : intention, langue détectée, langue et écriture de la réponse,
champ attendu, zones, boutons, vérification des chiffres).</figcaption></figure>
<div class="tw"><table>
<tr><th>Langue</th><th class="n">Tours réussis</th><th class="n">Langue détectée</th><th class="n">Médiane</th><th class="n">p95</th>
<th class="n">Rédigé par le modèle</th><th class="n">Écrit par le code</th><th class="n">Secours sans IA</th></tr>
{''.join(lignes_l)}
</table></div>
<p class="small muted">Médiane et p95 : tours qui passent par le modèle (les réponses écrites par le code prennent moins de 0,2 s : médiane {statistics.median(code) if code else 0:.1f} s).
Sources sur l'ensemble : {sources.get('llm', 0)} rédigées par le modèle, {sources.get('base_connaissances', 0)} écrites par le code (tableau, graphique, comparaison, hors domaine, services),
{sources.get('sans_ia', 0)} réponses de secours sans IA (modèle refusé deux fois par le contrôle : les chiffres restent justes).</p>

<h2><span class="num">2</span>Par cas</h2>
<div class="tw"><table><tr><th>Cas</th><th class="n">Tours réussis</th><th class="n">Médiane</th><th class="n">Max</th></tr>{''.join(lignes_c)}</table></div>

<h2><span class="num">3</span>La grille du jury</h2>
<div class="tw"><table><tr><th>Critère</th><th class="n">Sessions</th><th class="n">Tours réussis</th><th class="n">Temps moyen</th></tr>{''.join(lignes_g)}
<tr><td><b>Total</b></td><td class="n">{len({t['session'] for t in G})}</td><td class="n"><b>{g_ok}/{len(G)}</b></td><td></td></tr></table></div>

{section_conv}

<h2><span class="num">4</span>Ce que la première passe a révélé, et les corrections</h2>
<p>Avant les corrections, une vérification hors ligne de tous les messages, puis une première passe réelle ({p1_ok}/{len(P1)} tours réussis), ont montré :</p>
<div class="tw"><table>
<tr><th>Constat</th><th>Exemple</th><th>Correction</th></tr>
<tr><td>Relances courtes lues comme du français</td><td>« Put them in a table », « Nein, lieber in Gabès », « Hayır, Gabès'te olsun »</td>
<td>Une relance courte sans mot français garde la langue de la conversation (anglais, allemand, turc), comme le faisaient déjà les dialectes</td></tr>
<tr><td>Mots manquants</td><td>libyen « yebi », « masraf », « arkhas » ; turc « grafiğini », « fiyatların »</td><td>Ajoutés à la détection de la langue et à la lecture des demandes</td></tr>
<tr><td>Tableau et comparaison en français pour les dialectes</td><td>« a3melhom fi tableau » → « Voici le tableau des zones »</td>
<td>Textes en darija (arabizi) pour le tunisien, l'algérien et le libyen, comme le reste des réponses écrites par le code (à relire)</td></tr>
<tr><td>Correction ignorée</td><td>libyen « la, f Gabès » après Sfax : le modèle reposait la question du projet</td>
<td>Quand la conversation a déjà montré des zones, un critère nouveau déclenche la recherche par le code, même si le modèle pose une question</td></tr>
</table></div>

<h2><span class="num">5</span>Ce qui échoue encore</h2>
<div class="tw"><table><tr><th>Tour</th><th>Message</th><th>Écart</th></tr>{lignes_e}</table></div>
<div class="note warn"><b>Limites assumées.</b> Une phrase très courte peut appartenir à plusieurs langues : « البنك يحب ورقة على القرض » se lit en arabe standard comme en tunisien,
« t9der t7el… » en libyen comme en algérien. Afifa répond alors dans la langue la plus probable, dans la bonne écriture. Les textes en darija
(algérien et libyen servis avec les phrases tunisiennes, décision Q63), en allemand et en turc sont des traductions de l'équipe, à faire relire.</div>

<h2><span class="num">6</span>Exemples réels, une ligne par langue</h2>
<div class="tw"><table><tr><th>Langue</th><th>Question</th><th>Réponse d'Afifa (début)</th><th class="n">Temps</th></tr>{''.join(ex)}</table></div>
<p class="small muted">Les noms de zone en bleu sont des liens dans le front (qui ouvrent la zone sur la carte) ; les chiffres viennent de la plateforme (source et date dans la réponse).</p>
</main>"""

extra = """<style>.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0 8px}
.tile{border:1px solid var(--line);border-radius:8px;padding:10px 12px}.tile b{display:block;font-size:20pt;line-height:1.1}
.tile span{font-size:8.5pt;color:var(--ink-2)}td.n,th.n{text-align:right;white-space:nowrap}td.rep{font-size:9pt;white-space:pre-wrap}.zone{color:#1a5fae;font-weight:600}
.bouton{display:inline-block;border:1px solid var(--line);border-radius:10px;padding:0 6px;font-size:8.5pt;background:var(--panel)}</style>"""
SORTIE.write_text("<!doctype html>\n<html lang=\"fr\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                  "<title>Réponses d'Afifa en chiffres</title>\n" + STYLE + extra + "\n</head>\n<body>\n" + corps + "\n</body>\n</html>\n", encoding="utf-8")
print("écrit", SORTIE, ok, total, g_ok, len(G))
