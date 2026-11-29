"""D-BF18 : proposer ce qu'on peut apprendre des questions mal comprises.

Ce qu'Afifa apprend seule (D-BNF18) : des **synonymes**, c'est-à-dire une nouvelle façon d'écrire un nom que les
données de l'AFI connaissent déjà (lieu, zone, activité). Exemple des vraies questions : « jkendouba » pour Jendouba,
« sajnene » pour Sejnane. Un mot du visiteur absent du vocabulaire, qui ressemble beaucoup à un nom connu (ratio de
ressemblance ≥ `similarite_min` de config/afifa.yaml, même première lettre), devient une proposition, avec les
conversations où il a été vu. Jamais un prix, une disponibilité ou une condition : seulement des mots.
"""
from __future__ import annotations

import difflib
import re
from typing import Literal

from pydantic import BaseModel

from afifa.apprentissage.journal import Question
from commun.llm.garde_arguments import normaliser
from commun.vocabulaire import Vocabulaire

Sorte = Literal["lieu", "zone", "activite"]


class Cible(BaseModel):
    sorte: Sorte
    cle: str            # clé du lieu, code de la zone, code de l'activité (dans les données de l'AFI)
    nom: str            # le nom connu qui ressemble au mot du visiteur


class Proposition(BaseModel):
    terme: str          # le mot du visiteur, normalisé (minuscules, sans accents)
    cible: Cible
    similarite: float
    sessions: list[str]
    langues: list[str]
    exemples: list[str]  # questions anonymisées (3 au plus)


def forme(texte: str) -> str:
    return " ".join(normaliser(texte).split())


def noms_connus(vocabulaire: Vocabulaire) -> dict[str, Cible]:
    """Chaque nom connu (forme normalisée) → ce qu'il désigne dans les données de l'AFI."""
    connus: dict[str, Cible] = {}
    for a in vocabulaire.activites:
        for l in [*a.libelles, *a.synonymes]:
            if forme(l):
                connus.setdefault(forme(l), Cible(sorte="activite", cle=a.code, nom=a.canonique or l))
    for z in vocabulaire.zones:
        for n in z.noms:
            if forme(n):
                connus.setdefault(forme(n), Cible(sorte="zone", cle=z.code, nom=n))
    for lieu in vocabulaire.lieux:
        for n in [lieu.cle, *lieu.noms, *lieu.synonymes]:
            if forme(n):
                connus[forme(n)] = Cible(sorte="lieu", cle=lieu.cle, nom=lieu.cle)   # un lieu prime sur une zone
    return connus


# un mot d'au moins 5 signes, dont au moins 4 lettres ; un chiffre seul entre des lettres est une lettre d'arabizi
# (« masna3 », « 7anout » : 3 = ع, 7 = ح), jamais un nombre (« 2000m », « lot12 » ne sont pas des mots)
_MOT = re.compile(r"(?<![^\W_])(?:[^\W\d_]|(?<!\d)\d(?!\d))+(?![^\W_])")


def _mots(question: str) -> list[str]:
    return [forme(m) for m in _MOT.findall(question) if len(m) >= 5 and sum(c.isalpha() for c in m) >= 4]


class Index:
    """Les noms connus, prêts pour chercher les mots inconnus qui leur ressemblent (quelques ms par message)."""
    def __init__(self, vocabulaire: Vocabulaire):
        self.connus = noms_connus(vocabulaire)
        self.mots_connus = {m for nom in self.connus for m in nom.split()}
        self.candidats = [n for n in self.connus if len(n) >= 5 and " " not in n]

    def proches(self, texte: str, similarite_min: float) -> list[tuple[str, Cible, float]]:
        """Les mots du texte absents du vocabulaire qui ressemblent à un nom connu : (mot, cible, ressemblance)."""
        trouves = []
        for mot in _mots(texte):
            if mot in self.connus or mot in self.mots_connus:
                continue
            proches = [(difflib.SequenceMatcher(None, mot, n).ratio(), n) for n in self.candidats
                       if n[0] == mot[0] and abs(len(n) - len(mot)) <= 3]
            if proches and (meilleur := max(proches))[0] >= similarite_min:
                trouves.append((mot, self.connus[meilleur[1]], round(meilleur[0], 3)))
        return trouves


def proposer(questions: list[Question], vocabulaire: Vocabulaire, similarite_min: float) -> list[Proposition]:
    index = Index(vocabulaire)
    vues: dict[tuple[str, str, str], Proposition] = {}
    for q in questions:
        for mot, cible, ratio in index.proches(q.question, similarite_min):
            cle = (mot, cible.sorte, cible.cle)
            p = vues.setdefault(cle, Proposition(terme=mot, cible=cible, similarite=ratio, sessions=[],
                                                  langues=[], exemples=[]))
            if q.session not in p.sessions:
                p.sessions.append(q.session)
            if q.langue not in p.langues:
                p.langues.append(q.langue)
            if len(p.exemples) < 3 and q.question not in p.exemples:
                p.exemples.append(q.question)
    return sorted(vues.values(), key=lambda p: (-len(p.sessions), p.terme))
