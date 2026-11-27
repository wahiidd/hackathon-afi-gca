"""Agent Dalila 2.0, version 0 : compréhension par règles, recherche et score calculés en code.

La sortie suit le CONTRAT que le front sait jouer :
    { "message": str,            # texte de la bulle, avec **gras** et [[ZONE:id:nom]]
      "etapes": [Etape, ...],    # la visite guidée que Dalila joue sur la carte (peut être vide)
      "criteres": {...},         # ce que Dalila a compris (affiché pour transparence)
      "sources": [str, ...] }

Une Etape :
    { "cible": null | {"zone": id} | {"zones": [ids]} | {"polygone": [[lat,lng],...]},
      "zoom": int?, "texte": str, "objets": [Objet, ...], "choix": [{"label": str, "envoyer": str?}] }
Un Objet (ajouté sur la carte pendant l'étape) :
    { "type": "etiquette" | "polygone", "latlng"|"points": ..., "texte": str?, "couleur": str? }

Prochaine version : comprendre() et rediger() passent par le LLM (Gemini gratuit ou Ollama),
la recherche et le score restent en code. Le front ne change pas.
"""
from __future__ import annotations

import re
import unicodedata

import donnees

# ---------------------------------------------------------------- compréhension (v0 : règles)
MOTS_TRANSPORT = {
    "port": ["port", "mina", "ميناء", "مرفأ", "export", "exporter", "تصدير"],
    "aéroport": ["aeroport", "airport", "matar", "مطار"],
    "autoroute": ["autoroute", "highway", "otoroute", "الطريق السيارة"],
    "gare": ["gare", "train", "rail", "ferroviaire", "قطار", "محطة"],
}
MOTS_PETIT_BUDGET = ["pas cher", "moins cher", "petit budget", "budget limite", "rkhis", "ra5is", "رخيص", "cheap", "budget"]
MOTS_AIDES = ["subvention", "aide", "avantage", "incitation", "devreg", "développement régional", "incentive", "منحة", "حوافز"]


def _normaliser(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def comprendre(message: str) -> dict:
    t = _normaliser(message)
    criteres: dict = {}
    # Surface : « 3000 m² », « 3 000 m2 », « 2 ha », « 5000 metre »
    m = re.search(r"(\d[\d\s.,]*)\s*(m2|m²|metres?|mètres?|متر|m\b)", t)
    h = re.search(r"(\d+(?:[.,]\d+)?)\s*(ha|hectares?|هكتار)", t)
    if h:
        criteres["surface"] = float(h.group(1).replace(",", ".")) * 10000
    elif m:
        criteres["surface"] = float(re.sub(r"[\s.,]", "", m.group(1)))
    # Gouvernorat cité (français, sans accents, ou arabe)
    for gid, (fr, ar) in donnees.GOUVERNORATS.items():
        if _normaliser(fr) in t or ar in message:
            criteres["gouvernorat"] = fr
            break
    besoins = [nom for nom, mots in MOTS_TRANSPORT.items() if any(_normaliser(w) in t for w in mots)]
    if besoins:
        criteres["proche_de"] = besoins
    if any(_normaliser(w) in t for w in MOTS_PETIT_BUDGET):
        criteres["petit_budget"] = True
    if any(_normaliser(w) in t for w in MOTS_AIDES):
        criteres["aides"] = True
    return criteres


# ---------------------------------------------------------------- score de compatibilité
def score(z: dict, c: dict) -> tuple[int, list[str]]:
    """Note sur 100 et raisons lisibles. Tout est calculé à partir de la base."""
    points, raisons = 0, []
    if z["lots_dispo"] == 0:
        return 0, ["aucun lot disponible"]
    surf = c.get("surface")
    if surf:
        if (z["plus_grand_lot"] or 0) >= surf * 0.9:
            points += 35
            raisons.append(f"lots jusqu'à {z['plus_grand_lot']:,.0f} m²".replace(",", " "))
        else:
            raisons.append("lots trop petits pour votre surface")
    else:
        points += 20
    if c.get("gouvernorat"):
        if z["gouvernorat"] == c["gouvernorat"]:
            points += 20
            raisons.append(f"dans le gouvernorat de {z['gouvernorat']}")
    else:
        points += 10
    for besoin in c.get("proche_de", []):
        d = z["distances_km"].get(besoin)
        if d is not None:
            gain = max(0, 25 - d / 4)
            points += gain / max(1, len(c["proche_de"]))
            raisons.append(f"{besoin} à {d:g} km")
    if not c.get("proche_de"):
        points += 10
    if z["taux_subvention"]:
        points += 15 if c.get("aides") else 8
        raisons.append(f"aide de l'État de {z['taux_subvention']} %")
    if z["prix_subventionne"]:
        points += max(0, 10 - z["prix_subventionne"] / 15) * (2 if c.get("petit_budget") else 1)
    return min(100, round(points)), raisons


# ---------------------------------------------------------------- réponse et visite
def _fmt_prix(z: dict) -> str:
    if not z["prix"]:
        return "prix à confirmer avec l'AFI"
    if z["taux_subvention"]:
        return f"{z['prix_subventionne']} DT/m² après aide ({z['prix']} DT/m² sans aide)"
    return f"{z['prix']} DT/m²"


def repondre(message: str, historique: list | None = None) -> dict:
    c = comprendre(message)
    if not c:
        return {
            "message": "Bonjour ! Décrivez-moi votre projet : **activité**, **surface** souhaitée, **région**, "
                       "et ce qui compte pour vous (port, autoroute, budget, aides).",
            "etapes": [], "criteres": c, "sources": [],
            "suggestions": ["J'ai besoin de 3000 m² près d'un port", "Un petit lot pas cher à Kairouan",
                            "Quelles zones ont le plus d'aides ?"],
        }
    classes = sorted(((score(z, c), z) for z in donnees.zones()), key=lambda x: -x[0][0])
    top = [(s, raisons, z) for (s, raisons), z in classes if s > 0][:3]
    if not top:
        return {"message": "Je n'ai trouvé aucune zone avec des lots disponibles qui corresponde. "
                           "Voulez-vous élargir la recherche ou parler à un conseiller de l'AFI ?",
                "etapes": [], "criteres": c, "sources": []}

    compris = []
    if c.get("surface"): compris.append(f"{c['surface']:,.0f} m²".replace(",", " "))
    if c.get("gouvernorat"): compris.append(c["gouvernorat"])
    if c.get("proche_de"): compris.append("près d'un " + " / ".join(c["proche_de"]))
    if c.get("petit_budget"): compris.append("petit budget")
    if c.get("aides"): compris.append("avec aides de l'État")
    lignes = [f"J'ai compris : {', '.join(compris)}. Voici les {len(top)} meilleures zones :"]
    for s, raisons, z in top:
        lignes.append(f"• [[ZONE:{z['id']}:{z['nom_fr']}]] — compatibilité **{s}/100** : {', '.join(raisons[:3])}.")

    etapes = []
    if len(top) > 1:
        etapes.append({"cible": {"zones": [z["id"] for _, _, z in top]},
                       "texte": f"Suivez-moi ! J'ai trouvé **{len(top)} zones** qui correspondent à votre projet."})
    for rang, (s, raisons, z) in enumerate(top, 1):
        lots = donnees.lots_disponibles(z["id"], (c.get("surface") or 0) * 0.9)
        avec_contour = [l for l in lots if l["contour"]]
        objets = [{"type": "etiquette", "latlng": [z["lat"], z["lng"]],
                   "texte": f"{s}/100", "couleur": "#16a34a" if s >= 60 else "#f59e0b"}]
        texte = (f"**{rang}. {z['nom_fr']}** ({z['gouvernorat']}) — **{z['lots_dispo']} lots disponibles**, "
                 f"{_fmt_prix(z)}.\n" + " · ".join(raisons[:3]))
        etapes.append({"cible": {"zone": z["id"]}, "zoom": 13, "texte": texte, "objets": objets})
        if avec_contour:
            lot = avec_contour[0]
            etapes.append({
                "cible": {"polygone": lot["contour"]},
                "texte": f"Par exemple le **lot n° {lot['numero']}** : **{lot['surface']:,.0f} m²**, disponible.".replace(",", " "),
                "objets": [{"type": "polygone", "points": l["contour"], "couleur": "#22c55e"} for l in avec_contour[:12]],
            })
    meilleur = top[0][2]
    etapes.append({"cible": None, "texte": "Que voulez-vous faire maintenant ?",
                   "choix": [{"label": f"Les démarches pour {meilleur['nom_fr']}", "envoyer": f"Quelles démarches pour acheter un lot à {meilleur['nom_fr']} ?"},
                             {"label": "Comparer ces zones", "envoyer": "Compare ces zones"},
                             {"label": "Revenir à la discussion"}]})
    return {"message": "\n".join(lignes), "etapes": etapes, "criteres": c,
            "sources": [z["source"] for _, _, z in top]}
