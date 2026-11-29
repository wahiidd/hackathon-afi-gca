"""D-BNF7 : toute réponse vocale existe aussi en texte (critère : sur toutes les réponses).

La voix lit le champ `voix.texte`, préparé par le code à partir du message (lecture.py) ; le front affiche le message
avant de lancer la lecture (afifa-chat.ts : la réponse est ajoutée au fil, puis lue). Ici, on vérifie que la voix ne
dit rien de plus que l'écran : chaque mot du texte lu se retrouve dans le message affiché, une fois retirées les
phrases propres à la voix (« affiché à l'écran », unités en toutes lettres, repli annoncé).
"""
import re
import unicodedata

import pytest
import yaml
from pathlib import Path

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.communication.lecture import ECRAN, UNITES, NOTES_REPLI

JEU = yaml.safe_load((Path(__file__).resolve().parents[1] / "non_regression" / "afifa_fr_en_ar.yaml")
                     .read_text(encoding="utf-8"))
AUTRES = ["aslema labes?", "عسلامة، لاباس؟", "Hallo, wie geht's?", "Merhaba, nasılsın?", "wesh, rak labas?"]
ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")


def _mots(texte: str) -> set[str]:
    t = unicodedata.normalize("NFKD", texte.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return {m for m in re.findall(r"[^\W\d_]{4,}", t)}


PROPRES_A_LA_VOIX = set().union(*(_mots(" ".join(v.values())) for v in ECRAN.values()),
                                *(_mots(" ".join(m for _, m in u)) for u in UNITES.values()),
                                *(_mots(n) for n in NOTES_REPLI.values()))


@pytest.mark.parametrize("cas", JEU + [{"message": m} for m in AUTRES], ids=lambda c: c["message"][:30])
def test_la_voix_ne_dit_rien_que_l_ecran_ne_montre(fabriquer, cas):
    afifa, _ = fabriquer({})
    historique = [MessageHistorique(role="assistant", content=ZONES)] if cas.get("contexte") == "zones" else []
    r = afifa.repondre(RequeteChat(message=cas["message"], history=historique))
    assert r.message.strip()                                             # le texte existe toujours
    assert r.voix and r.voix["texte"]
    ecran = _mots(re.sub(r"\[\[(?:ZONE|LOT):[^:\]]*:([^\]]*)\]\]", r"\1", r.message))
    en_plus = _mots(r.voix["texte"]) - ecran - PROPRES_A_LA_VOIX
    assert not en_plus, f"la voix dit des mots absents de l'écran : {sorted(en_plus)[:10]}"
