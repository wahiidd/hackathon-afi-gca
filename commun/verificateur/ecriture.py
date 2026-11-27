"""D-BF3 : la réponse est dans l'écriture du visiteur (lettres arabes, lettres latines ou arabizi).

Règles simples, mesurées sur les lettres du texte une fois les balises et les adresses retirées :
- « arabe » : au moins la moitié des lettres sont arabes ;
- « latine » : au plus 30 % de lettres arabes ;
- « arabizi » : comme « latine », et au moins un mot arabizi, c'est-à-dire un chiffre suivi de lettres
  (« 3andi », « 9rib », « n7eb », « ba3d »). Du français seul n'est donc pas de l'arabizi.
"""
from __future__ import annotations

import re
from typing import Literal

Ecriture = Literal["arabe", "latine", "arabizi"]

LETTRE_ARABE = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
LETTRE_LATINE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-ž]")
MOT_ARABIZI = re.compile(r"(?i)\b[a-z]*[2356789][a-z]+\b")
BALISE = re.compile(r"\[\[.*?\]\]")
ADRESSE = re.compile(r"https?://\S+")


def ecriture_conforme(texte: str, ecriture: Ecriture) -> bool:
    propre = ADRESSE.sub(" ", BALISE.sub(" ", texte))
    arabes, latines = len(LETTRE_ARABE.findall(propre)), len(LETTRE_LATINE.findall(propre))
    total = arabes + latines
    if total == 0:
        return True
    part_arabe = arabes / total
    if ecriture == "arabe":
        return part_arabe >= 0.5
    if ecriture == "latine":
        return part_arabe <= 0.3
    return part_arabe <= 0.3 and bool(MOT_ARABIZI.search(propre))
