"""D-BF20 : le raisonnement sur le graphe dans la conversation (« un projet de pêche… »).

Se déclenche seulement pour un secteur que la plateforme ne connaît pas comme activité (pêche, agriculture :
`secteurs_conseil` de donnees/ontologie/complements.yaml) ; sinon la recherche habituelle garde son fil. Le code :
1. demande au raisonneur le conseil (organismes, commodités utiles, zones proches, chemin expliqué) ;
2. appelle `search_zones(only_available)` (gouvernorat du visiteur s'il en donne un) : les chiffres des zones (prix,
   lots libres) viennent de l'outil, et l'on garde, dans l'ordre de la plateforme, les zones proches de la commodité ;
3. le modèle écrit 2 ou 3 phrases sans chiffre ; le code ajoute le chemin (« pourquoi ») et les zones, vérifiés.
"""
from __future__ import annotations

import yaml

from afifa.graphe import regles
from afifa.graphe.langue import NOMS_LANGUES
from afifa.ontologie.generer import COMPLEMENTS
from afifa.ontologie.raisonner import Conseil, Raisonneur

ZONES_MAX = 3
TEXTES = {
    "fr": {"pourquoi": "Pourquoi", "releve": "À contacter", "besoin": "a besoin de", "zones": "Zones de l'AFI proches ({c}), avec des lots libres :",
           "aucune": "Aucune zone de l'AFI proche ({c}) n'a de lot libre aujourd'hui.", "lots": "lots libres", "source": "source : ontologie de l'AFI et pages officielles citées"},
    "en": {"pourquoi": "Why", "releve": "To contact", "besoin": "needs", "zones": "AFI zones near ({c}), with free plots:",
           "aucune": "No AFI zone near ({c}) has a free plot today.", "lots": "free plots", "source": "source: AFI ontology and cited official pages"},
    # Campagne du 28/11 : en allemand, le détail en français était recopié par le modèle. Traduction de l'équipe, à relire.
    "de": {"pourquoi": "Warum", "releve": "Ansprechpartner", "besoin": "braucht", "zones": "AFI-Zonen in der Nähe ({c}) mit freien Grundstücken:",
           "aucune": "Keine AFI-Zone in der Nähe ({c}) hat heute ein freies Grundstück.", "lots": "freie Grundstücke", "source": "Quelle: Ontologie der AFI und zitierte offizielle Seiten"},
    "tr": {"pourquoi": "Neden", "releve": "Başvurulacak kurum", "besoin": "ihtiyaç duyar", "zones": "Yakındaki ({c}) boş arsası olan AFI bölgeleri:",
           "aucune": "Bugün yakında ({c}) boş arsası olan AFI bölgesi yok.", "lots": "boş arsa", "source": "Kaynak: AFI ontolojisi ve belirtilen resmî sayfalar"},
    "ar": {"pourquoi": "السبب", "releve": "الجهة المعنية", "besoin": "يحتاج إلى", "zones": "مناطق الوكالة القريبة ({c})، وفيها مقاسم شاغرة:",
           "aucune": "لا توجد اليوم منطقة للوكالة قريبة ({c}) فيها مقاسم شاغرة.", "lots": "مقاسم شاغرة", "source": "المصدر: أنطولوجيا الوكالة والصفحات الرسمية المذكورة"},
}


def secteurs_conseil() -> set[str]:
    c = yaml.safe_load(COMPLEMENTS.read_text(encoding="utf-8"))
    return {f"secteur_{k}" for k in c.get("secteurs_conseil", {})}


def declencher(message: str, langue: str, raisonneur: Raisonneur | None, vocabulaire=None) -> Conseil | None:
    """Le conseil, seulement si le message ne donne ni activité connue de la plateforme ni surface : « 1 hectare à
    Gabès pour une conserverie de poisson » garde la recherche habituelle (études du 27/11), qui tient ces critères."""
    if raisonneur is None:
        return None
    criteres = regles.criteres(message, langue, vocabulaire)
    if "activity" in criteres or "min_area_m2" in criteres:
        return None
    conseil = raisonneur.conseiller(message, langue, gouvernorat=regles.gouvernorat(message))
    if conseil is None or conseil.concept.id not in secteurs_conseil():
        return None
    return conseil


def arguments_recherche(message: str) -> dict:
    a: dict = {"only_available": True, "limit": 50}
    if (g := regles.gouvernorat(message)) is not None:
        a["governorate"] = g
    return a


def preparer(tour, conseil: Conseil, enveloppe) -> dict:
    """Les zones du conseil qui ont des lots libres (ordre de la plateforme) et leurs faits {F…}."""
    proches = {z.code_zone: z for z in conseil.zones}
    lignes = (enveloppe.data or {}).get("zones") or [] if enveloppe is not None else []
    retenues = [proches[str(z.get("code_zone"))] for z in lignes if str(z.get("code_zone")) in proches][:ZONES_MAX]
    faits: dict[str, dict[str, str]] = {}
    for z in retenues:
        for f in tour.table.faits:
            if f.entite == f"zone:{z.code_zone}" and enveloppe is not None and f.appel_id == enveloppe.appel_id:
                for champ in ("lots_available", "price_m2"):
                    if f.chemin.endswith("." + champ):
                        faits.setdefault(z.code_zone, {})[champ] = f.id
    retenu = conseil.model_copy(update={"zones": retenues})
    return {"conseil": retenu, "faits": {i for d in faits.values() for i in d.values()}, "faits_par_zone": faits}


def _langue(tour) -> str:
    return "ar" if tour.langue.ecriture == "arabe" else (tour.langue.code if tour.langue.code in TEXTES else "fr")


def gabarit(tour) -> str:
    """La synthèse écrite par le code : le chemin (pourquoi), l'organisme, puis les zones avec leurs faits."""
    d = tour.conseil
    c: Conseil = d["conseil"]
    t = TEXTES[_langue(tour)]
    commodites = ", ".join(x.nom for x in c.commodites)
    lignes = [f"{t['pourquoi']} : " + " ; ".join(f"{l.de} → {l.relation} → {l.vers}" for l in c.chemin
                                                  if l.vers_id != "zones") + "."]
    if c.organismes:
        lignes.append(f"{t['releve']} : " + ", ".join(o.nom for o in c.organismes) + ".")
    if c.commodites:
        if c.zones:
            lignes.append(t["zones"].format(c=commodites))
            for z in c.zones:
                f = d["faits_par_zone"].get(z.code_zone, {})
                balise = "{" + tour.table.balise_de(f"zone:{z.code_zone}") + "}"
                details = [f"{{{f['lots_available']}}} {t['lots']}"] if "lots_available" in f else []
                if "price_m2" in f:
                    details.append(f"{{{f['price_m2']}}} DT/m²")
                lignes.append(f"- {balise} : " + ", ".join(details) if details else f"- {balise}")
        else:
            lignes.append(t["aucune"].format(c=commodites))
    lignes.append(f"({t['source']})")
    return "\n".join(lignes)


def assembler(texte_llm: str | None, tour) -> str:
    from afifa.traitement.qualification import LIGNE_DE_ZONE
    texte = "\n".join(l for l in (texte_llm or "").splitlines() if not LIGNE_DE_ZONE.match(l)).strip()
    return (texte + "\n\n" if texte else "") + gabarit(tour)


def contexte(tour) -> str:
    """Ce que le modèle reçoit : le chemin en mots et les balises des zones ; aucun chiffre (comme le score)."""
    c: Conseil = tour.conseil["conseil"]
    chemin = " ; ".join(f"{l.de} → {l.relation} → {l.vers}" for l in c.chemin if l.vers_id != "zones")
    zones = ", ".join("{" + tour.table.balise_de(f"zone:{z.code_zone}") + "}" for z in c.zones)
    return (f"Le graphe de connaissances de l'AFI relie : {chemin}."
            + (f" Zones de l'AFI proches ({', '.join(x.nom for x in c.commodites)}) avec des lots libres : {zones}."
               if zones else "")
            + " Écris 2 ou 3 phrases courtes et bienveillantes, sans liste et sans aucun chiffre, qui expliquent ce lien "
              "au visiteur : à quel organisme s'adresser et pourquoi ces zones. Le code ajoute sous ton texte le "
              "chemin, l'organisme et les zones avec leurs chiffres : ne les recopie pas. Ne garantis ni aide ni lot."
            + f" Écris en {NOMS_LANGUES.get(tour.langue.code, 'français')}, la langue du visiteur.")
