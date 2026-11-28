"""Les trois langues d'Afif (B38, A-BF01 : « répondre en arabe, français et tunisien, dans la langue de l'utilisateur »).

    langue = detecter("chnowa el ajel mta3 el fasl 104 ?")     # Langue(code="tn", ecriture="arabizi", rendu="fr")
    texte = rendre(texte_du_code, langue)                       # gabarits arabes, ou phrase d'accueil tunisienne

Décision Q81 :
- détection par le code, sans LLM : lettres arabes → « ar », sauf si un mot tunisien du lexique commun
  (commun/langue/tunisien.yaml) y figure → « tn » écrit en arabe ; lettres latines avec un mot ou un chiffre-lettre
  arabizi → « tn » écrit en arabizi ; sinon « fr » ;
- rendu des réponses écrites par le code : « ar » et le tunisien écrit en lettres arabes → gabarits ARABES
  (donnees/afif/gabarits_ar.yaml) ; le tunisien en arabizi → gabarits FRANÇAIS, comme décidé en B05 (les textes de
  l'AFI et les échanges internes sont en français ; aucun gabarit tunisien relu n'existe), précédés d'une phrase
  d'accueil en tunisien. La garde (refus) et le message d'indisponibilité ont déjà leur version tunisienne ;
- les chiffres, dates, références et identifiants de règles ne sont jamais traduits : le vérificateur les contrôle
  après la traduction, comme avant.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

from commun.langue.tunisien import marqueurs_arabe, marqueurs_arabizi

FICHIER = Path(__file__).resolve().parents[1] / "donnees" / "afif" / "gabarits_ar.yaml"
CHIFFRE_LETTRE = re.compile(r"\b[a-z]*[2356789][a-z]+\b|\b[a-z]+[2356789][a-z]*\b", re.IGNORECASE)
MOT_ARABE = re.compile(r"[؀-ۿ]+")
MOT_LATIN = re.compile(r"[a-zà-ÿ']+", re.IGNORECASE)
# Mots français courants : s'il en reste dans une réponse arabe, une phrase n'a pas de gabarit (test de couverture)
MOTS_FRANCAIS = {"le", "la", "les", "des", "du", "de", "et", "est", "une", "un", "pour", "dans", "sur", "pas",
                 "avec", "selon", "aucune", "aucun", "que", "qui", "à", "au", "aux"}


class Langue(BaseModel):
    code: Literal["fr", "ar", "tn"]
    ecriture: Literal["latine", "arabe", "arabizi"]
    rendu: Literal["fr", "ar"]                   # langue des gabarits écrits par le code


def _langue(code: str, ecriture: str) -> Langue:
    rendu = "ar" if code == "ar" or (code == "tn" and ecriture == "arabe") else "fr"
    return Langue(code=code, ecriture=ecriture, rendu=rendu)


def detecter(message: str, choisie: str = "auto") -> Langue:
    """La langue du message ; `choisie` (fr, ar, tn) l'impose (le tunisien choisi suit l'écriture du message)."""
    arabes = sum(1 for c in message if "؀" <= c <= "ۿ")
    lettres = sum(1 for c in message if c.isalpha()) or 1
    en_arabe = arabes / lettres >= 0.5
    if choisie == "fr":
        return _langue("fr", "latine")
    if choisie == "ar":
        return _langue("ar", "arabe")
    mots = set(MOT_ARABE.findall(message)) if en_arabe else {m.lower() for m in MOT_LATIN.findall(message)}
    if en_arabe:
        tunisien = choisie == "tn" or bool(mots & marqueurs_arabe())
        return _langue("tn", "arabe") if tunisien else _langue("ar", "arabe")
    if choisie == "tn" or CHIFFRE_LETTRE.search(message) or mots & marqueurs_arabizi():
        return _langue("tn", "arabizi")
    return _langue("fr", "latine")


@lru_cache(maxsize=1)
def gabarits() -> dict:
    donnees = yaml.safe_load(FICHIER.read_text(encoding="utf-8"))
    phrases = sorted(((fr, ar) for fr, ar in donnees["phrases"]), key=lambda p: -len(p[0]))
    motifs = [(re.compile(m), r) for m, r in donnees.get("motifs", [])]
    return {"phrases": phrases, "motifs": motifs, "accueil": donnees["accueil_tunisien"]}


def en_arabe(texte: str) -> str:
    """Le texte écrit par le code, avec chaque phrase fixe remplacée par son gabarit arabe (chiffres intacts)."""
    g = gabarits()
    for fr, ar in g["phrases"]:
        texte = texte.replace(fr, ar)
    for motif, remplacement in g["motifs"]:
        texte = motif.sub(remplacement, texte)
    return texte


def francais_restant(texte: str) -> list[str]:
    """Les mots français courants restés dans un texte arabe (vide si tout est traduit)."""
    sans_noms = re.sub(r"«[^»]*»|https?://\S+|\b[\w-]+_[\w-]+\b|\([^()]*PROJET À VALIDER[^()]*\)", " ", texte)
    return [m for m in MOT_LATIN.findall(sans_noms) if m.lower() in MOTS_FRANCAIS]


def rendre(texte: str, langue: Langue, *, ecrit_par_le_code: bool) -> str:
    """La réponse dans la langue de l'utilisateur. Un texte du LLM est laissé tel quel (il a reçu la langue)."""
    if not ecrit_par_le_code:
        return texte
    if langue.rendu == "ar":
        texte = en_arabe(texte)
    if langue.code == "tn":
        accueil = gabarits()["accueil"][langue.ecriture]
        if not texte.startswith(accueil):
            texte = f"{accueil}\n{texte}"
    return texte
