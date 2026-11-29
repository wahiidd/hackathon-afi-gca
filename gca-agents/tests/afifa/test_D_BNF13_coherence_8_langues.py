"""D-BNF13 : mêmes zones et mêmes chiffres dans les 8 langues (critère : 100 % sur le jeu de test).

Une même demande, posée dans chacune des 9 variantes (fr, en, ar, de, tr, tunisien en arabizi et en lettres arabes,
algérien, libyen), sur la même conversation : les zones citées, leur ordre et chaque valeur chiffrée sont identiques.
Les chemins écrits par le code sont testés sans LLM (le LLM factice ne répond pas : faux.requetes vide).
"""
import re

import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat

ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")

ESTIMATION = {"fr": "Combien coûterait 3000 m² ?", "en": "How much would 3000 m² cost?",
              "ar": "كم سيكلف 3000 متر مربع؟", "de": "Wie viel würden 3000 m² kosten?", "tr": "3000 m² ne kadar tutar?",
              "tn": "9adech yeklef 3000 metre?", "tn_ar": "قداش يكلف 3000 متر؟", "dz": "chhal yeklef 3000 metre?",
              "ly": "gadesh yeklef 3000 metr?"}
TABLEAU = {"fr": "Mets-les dans un tableau", "en": "Put them in a table", "ar": "ضعها في جدول",
           "de": "Zeig sie mir in einer Tabelle", "tr": "Bunları tablo halinde göster", "tn": "a3melhom fi tableau",
           "tn_ar": "اعملهم في جدول", "dz": "dir-hom f tableau", "ly": "dirhom fi jadwal"}
BUDGET = {"fr": "J'ai un budget de 100 000 DT pour 3000 m²", "en": "I have a budget of 100000 TND for 3000 m²",
          "ar": "عندي ميزانية 100000 دينار لـ 3000 متر مربع", "de": "Ich habe ein Budget von 100000 TND für 3000 m²",
          "tr": "3000 m² için 100000 TND bütçem var", "tn": "3andi budget 100000 DT l 3000 metre",
          "tn_ar": "عندي ميزانية 100000 دينار لـ 3000 متر", "dz": "3andi budget 100000 DT l 3000 metre",
          "ly": "3andi budget 100000 DT l 3000 metr"}


def _req(message):
    return RequeteChat(message=message, history=[MessageHistorique(role="assistant", content=ZONES)])


def _zones(texte: str) -> list[str]:
    return re.findall(r"\[\[ZONE:(\w+):", texte)


def _empreinte(r) -> tuple:
    """Ce qui doit être identique d'une langue à l'autre : zones dans l'ordre, valeurs des faits utilisés, graphique."""
    valeurs = sorted((f.libelle or "", str(f.valeur)) for f in r.faits)
    g = r.graphique
    return (tuple(_zones(r.message)), tuple(valeurs),
            (tuple(g["valeurs"]), tuple(g["codes_zone"])) if g else None,
            tuple(tuple(_zones(l[0]) + [re.sub(r"\D", "", c) for c in l[1:]]) for l in r.tableau["lignes"])
            if r.tableau else None)


@pytest.mark.parametrize("jeu", [ESTIMATION, BUDGET, TABLEAU], ids=["estimation", "budget", "tableau"])
def test_meme_demande_memes_zones_memes_chiffres(fabriquer, jeu):
    afifa, faux = fabriquer({})
    empreintes = {}
    for langue, message in jeu.items():
        r = afifa.repondre(_req(message))
        assert r.verification.ok, (langue, r.verification.rejets)
        assert _zones(r.message) or r.tableau, (langue, r.message[:120])
        empreintes[langue] = _empreinte(r)
    reference = empreintes["fr"]
    differentes = {k: v for k, v in empreintes.items() if v != reference}
    assert not differentes, f"différent du français : {sorted(differentes)}"
    assert faux.requetes == []


def test_la_meme_estimation_dit_les_memes_couts_dans_chaque_langue(fabriquer):
    """Les coûts indicatifs (faits dérivés) sont les mêmes nombres, quelle que soit la langue."""
    afifa, _ = fabriquer({})
    couts = {l: sorted(f.valeur for f in afifa.repondre(_req(m)).faits if (f.libelle or "").startswith("coût indicatif"))
             for l, m in ESTIMATION.items()}
    assert all(v == couts["fr"] for v in couts.values()) and couts["fr"] == [96000, 96000, 114000]
