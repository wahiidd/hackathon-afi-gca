"""A-BF06 : contrôle des pièces d'un dossier (art. 29 et 30) par une liste minimale, signalée incomplète.

Critère du cahier [06] (BF06) : « liste d'anomalies avec source ». Les CCAG et les modèles validés de l'AFI ne sont
pas dans nos données (docs/decisions.md §3) : ces contrôles sont dits « non contrôlables » et rien n'est jamais
déclaré conforme.
"""
import json
import re

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.pieces import controle

CONTROLABLES = ["besoin_specifications", "allotissement", "criteres_methodologie", "pieces_generales",
                "pieces_particulieres"]
NON_CONTROLABLES = ["ccag_applicable", "coherence_ccag", "modeles_afi", "mentions_marche_ecrit"]
CONFORME = re.compile(r"\bconformes?\b", re.IGNORECASE)
RESERVE = "résumé du cahier, à vérifier sur le JORT"


def _toujours_signale(resultat: controle.ResultatControle) -> None:
    assert resultat.projet_a_valider and "PROJET À VALIDER" in resultat.texte
    assert resultat.controle_partiel and "Contrôle PARTIEL" in resultat.texte
    assert "CCAG" in resultat.avertissement and "modèles" in resultat.avertissement
    assert "docs/decisions.md §3" in resultat.avertissement and resultat.avertissement in resultat.texte
    assert not CONFORME.search(resultat.model_dump_json())


def test_referentiel_chaque_controle_a_sa_source_et_son_rang():
    ref = controle.referentiel()
    assert [c["id"] for c in ref["controles"]] == CONTROLABLES + NON_CONTROLABLES
    assert ref["reserve"] == RESERVE
    for c in ref["controles"]:
        assert c["source"]["section"].startswith("[06]"), c["id"]
        assert c["source"]["rang"] in (1, 3, 4), c["id"]
        assert (c["controle"] == "presence") == (c["id"] in CONTROLABLES), c["id"]
        assert (c["controle"] == "presence") or c["motif"], c["id"]


def test_piece_manquante_signalee_avec_sa_source():
    presentes = [i for i in CONTROLABLES if i != "pieces_particulieres"]
    r = controle.controler(presentes, ref="AO fictif")
    assert [a.id for a in r.manquantes] == ["pieces_particulieres"]
    manquante = r.manquantes[0]
    assert manquante.statut == "manquante" and manquante.etiquette == "[Réglementaire]"
    assert manquante.articles == ["29"] and manquante.section.startswith("[06]") and manquante.reserve == RESERVE
    ligne = next(l for l in r.texte.splitlines() if manquante.libelle in l and "manquante" in l)
    assert "art. 29" in ligne and "[06]" in ligne and RESERVE in ligne and ligne.startswith("- [Réglementaire]")
    assert [p.id for p in r.presentes] == presentes
    _toujours_signale(r)


@pytest.mark.parametrize("presentes", [[], CONTROLABLES, CONTROLABLES + NON_CONTROLABLES])
def test_rien_n_est_jamais_declare_conforme(presentes):
    r = controle.controler(presentes)
    # Même si tout est déclaré présent, les contrôles sans CCAG ni modèle restent non contrôlables
    assert [x.id for x in r.non_controlables] == NON_CONTROLABLES
    assert all(x.statut == "non contrôlable" and x.motif for x in r.non_controlables)
    assert not {p.id for p in r.presentes} & set(NON_CONTROLABLES)
    assert {x.id for x in r.presentes} | {x.id for x in r.manquantes} == set(CONTROLABLES)
    _toujours_signale(r)


def test_motifs_et_rangs_des_non_controlables():
    non = {x.id: x for x in controle.controler([]).non_controlables}
    assert "CCAG" in non["ccag_applicable"].motif and non["ccag_applicable"].etiquette == "[Contractuel]"
    assert "modèles" in non["modeles_afi"].motif and non["modeles_afi"].etiquette == "[Interne AFI]"
    assert non["mentions_marche_ecrit"].articles == ["30"] and "texte" in non["mentions_marche_ecrit"].motif


def test_piece_presente_est_seulement_declaree():
    r = controle.controler(["pieces_particulieres"])
    assert "contenu et clauses non vérifiés" in r.texte


def test_piece_inconnue_refusee():
    with pytest.raises(ValueError, match="inconnue"):
        controle.controler(["reglement_invente"])


def test_routes_sans_appel_au_llm(fabriquer):
    afif, faux = fabriquer()
    with TestClient(creer_app(afif)) as c:
        liste = c.get("/afif/pieces").json()
        r = c.post("/afif/pieces/controle", json={"ref": "AO fictif", "pieces_presentes": ["allotissement"]})
        refus = c.post("/afif/pieces/controle", json={"pieces_presentes": ["inconnue_x"]})
        extra = c.post("/afif/pieces/controle", json={"pieces_presentes": [], "conforme": True})
    assert [x["id"] for x in liste["controles"]] == CONTROLABLES + NON_CONTROLABLES
    assert liste["controle_partiel"] is True and "CCAG" in liste["avertissement"]
    assert r.status_code == 200
    corps = r.json()
    assert corps["ref"] == "AO fictif" and [x["id"] for x in corps["presentes"]] == ["allotissement"]
    assert "pieces_particulieres" in [x["id"] for x in corps["manquantes"]]
    assert corps["projet_a_valider"] is True and corps["controle_partiel"] is True
    assert not CONFORME.search(json.dumps(corps, ensure_ascii=False))
    assert refus.status_code == 400 and "pieces_particulieres" in refus.json()["detail"]
    assert extra.status_code == 422
    assert faux.requetes == []                                                  # aucun LLM
