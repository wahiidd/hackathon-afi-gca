"""Le contrôle des pièces dans la discussion (A-BF06) : règles fixes, sans LLM, appelées par `Afif.repondre()`.

- « contrôle les pièces du dossier : CCAP, allotissement » → les pièces écrites après « : » (ou à la ligne) sont
  comparées à la liste minimale (afif/pieces/controle.py) ;
- « quelles pièces manquent pour ce dossier ? » → la liste minimale, et la question « quelles pièces contient-il ? ».

Les noms de pièces sont reconnus par des mots fixes. Ce qui n'est pas reconnu est redit tel quel (« hors de la liste
minimale »), jamais deviné ; une pièce dite absente (« pas de CCAP ») n'est pas comptée présente.
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

from afif.garde import normaliser
from afif.pieces import controle
from commun.contrats import Citation

if TYPE_CHECKING:
    from afif.communication.contrat import ReponseAfif
    from afif.graphe.pipeline import Afif, Tour

# Les motifs lisent le texte « normalisé » (sans accents ; « وثائق » y devient « وثايق »)
PIECES = re.compile(r"\bpieces?\b|وثايق|الاوراق|المويدات")
ACTION = re.compile(r"\b(?:control\w*|verifi\w*|manqu\w*|liste|complet\w*|check\w*|na9[se]\w*|nakes\w*)\b|"
                    r"راقب|مراقبه|تثبت|دقق|ناقص|تنقص|قايمه")
DOSSIER = re.compile(r"\b(?:dossiers?|dao|cahier des charges|ccap|cpt|cps)\b|pieces manquantes|pieces du marche|"
                     r"ملف|الصفقه")
# Une question de délai ou sur le contenu d'un article n'est pas un contrôle de dossier
AUTRE = re.compile(r"\b(?:delais?|articles?|art\.|que dit|que prevoit|explique|selon|commissions?)\b|اجل|الفصل")
SEPARATION = re.compile(r"[:：\n]")
NEGATION = re.compile(r"\b(?:sans|pas|non|ni|aucune?|manque\w*|manquante?s?|absente?s?)\b|بدون|ناقص|مفقود")
REF = re.compile(r"\b(?:AO|DAO|appel d['’]offres)\s*(?:n[°o]\s*)?\d{1,3}\s*/\s*\d{4}\b", re.IGNORECASE)
NOMS = {
    "criteres_methodologie": r"\bcriteres?\b|methodologie",
    "besoin_specifications": r"\bbesoins?\b|specifications?",
    "allotissement": r"allotissement|الاقساط",
    "pieces_generales": r"pieces generales",
    "pieces_particulieres": r"pieces particulieres|\bccap\b|\bcpt\b|cahier des charges",
    "ccag_applicable": r"\bccag\b",
    "modeles_afi": r"\bmodeles?\b",
}

QUESTION = ("Quelles pièces le dossier contient-il ? Écrivez-les après deux points, par exemple : « contrôle les "
            "pièces du dossier : allotissement, CCAP ».")


def demande_pieces(message: str) -> bool:
    """Vrai si le message demande le contrôle des pièces d'un dossier (sans LLM)."""
    tete = normaliser(SEPARATION.split(message, maxsplit=1)[0])
    return bool(PIECES.search(tete) and ACTION.search(tete) and DOSSIER.search(normaliser(message))
                and not AUTRE.search(tete))


def lire_pieces(message: str) -> tuple[list[str], list[str]] | None:
    """(identifiants déclarés présents, noms non reconnus), ou None si le message ne liste aucune pièce."""
    parties = SEPARATION.split(message, maxsplit=1)
    segments = [s for s in re.split(r"[,;،؛\n]", parties[1] if len(parties) > 1 else "") if s.strip(" .?!-•")]
    if not segments:
        return None
    presentes: set[str] = set()
    hors_liste: list[str] = []
    for segment in segments:
        nie = False                                        # « pas de CCAP et CPT » : la négation vaut pour la suite
        for morceau in re.split(r"\s+et\s+", segment):
            nom = morceau.strip(" .?!-•*«»\"")
            texte = normaliser(nom)
            nie = nie or bool(NEGATION.search(texte))
            trouves = [i for i, motif in NOMS.items() if re.search(motif, texte)]
            if "criteres_methodologie" in trouves:         # « critères du cahier des charges » : seuls les critères
                trouves = ["criteres_methodologie"]
            if not trouves and nom:
                hors_liste.append(nom[:80])
            elif not nie:
                presentes.update(trouves)
    return [i for i in controle.identifiants() if i in presentes], hors_liste[:20]


def _citations() -> list[Citation]:
    """Les sources du référentiel, non vérifiées sur l'original."""
    vues: dict[tuple, Citation] = {}
    for c in controle.referentiel()["controles"]:
        s = c["source"]
        article = ", ".join(s["articles"]) or None
        vues.setdefault((s["section"], article), Citation(
            citation=s["section"], article=article, verifie=False, rang=s["rang"],
            origine=f"referentiel:pieces:{c['id']}"))
    # L'avertissement renvoie à ce paragraphe : citée, sa référence passe le vérificateur (D-BNF1)
    manquantes = Citation(citation="docs/decisions.md §3 (« Données manquantes »)", verifie=False,
                          origine="referentiel:pieces:avertissement")
    return [*vues.values(), manquantes]


def _liste_minimale(ref: str | None) -> str:
    r = controle.referentiel()
    lignes = [f"Contrôle des pièces du dossier{f' {ref}' if ref else ''}", r["avertissement"],
              "Liste minimale à réunir :"]
    for c in r["controles"]:
        s = c["source"]
        articles = f" ; art. {', '.join(s['articles'])}" if s["articles"] else ""
        motif = f" : {c['motif']}" if c["controle"] == "non_controlable" else ""
        lignes.append(f"- {controle.ETIQUETTES_RANG[s['rang']]} {c['libelle']}{motif}. "
                      f"Source : {s['section']}{articles} ({r['reserve']}).")
    return "\n".join([*lignes, QUESTION, controle.PROJET])


def chemin_pieces(afif: Afif, tour: Tour, debut: float) -> ReponseAfif:
    message = tour.requete.message
    trouvee = REF.search(message)
    ref = trouvee.group(0)[:40] if trouvee else None
    lues = lire_pieces(message)
    tour.citations = _citations()
    if lues is None:
        texte = _liste_minimale(ref)
        details = {"ref": ref, "declarees": None, "controles": controle.identifiants()}
    else:
        presentes, hors_liste = lues
        resultat = controle.controler(presentes, ref)
        texte = resultat.texte
        if hors_liste:
            noms = ", ".join(f"« {n} »" for n in hors_liste)
            note = (f"Déclarées mais hors de la liste minimale : {noms}. Elles ne sont ni comptées présentes ni "
                    "contrôlées : à rapprocher par une personne.")
            texte = texte.replace(controle.PROJET, f"{note}\n{controle.PROJET}")
        details = {**resultat.model_dump(exclude={"texte"}), "declarees": presentes, "hors_liste": hors_liste}
    return afif._reponse(tour, debut, texte, "sans_ia", "controle_pieces", projet=True, details=details)
