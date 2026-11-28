"""A-UI (application web) et A-BF16 : le tableau de bord de la Direction Générale s'affiche sans réseau.

La démo tourne en local : la page ne charge aucun script, aucune feuille de style ni aucune police à l'extérieur ;
ses graphiques sont des barres dessinées par son propre code à partir du JSON de la route des données.
"""
import re

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app


@pytest.fixture
def page(fabriquer):
    afif, _ = fabriquer()
    with TestClient(creer_app(afif)) as c:
        r = c.get("/afif/tableau-de-bord")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    return r.text


def test_aucune_adresse_externe(page):
    assert "http://" not in page and "https://" not in page
    # ni adresse sans protocole (« //serveur/… ») dans une balise ou une feuille de style
    assert not re.search(r"""(?:src|href)\s*=\s*["']?\s*//|url\(\s*["']?\s*//|@import""", page, re.IGNORECASE)


def test_aucun_fichier_a_charger(page):
    assert not re.search(r"<script[^>]*\ssrc\s*=", page, re.IGNORECASE)
    assert not re.search(r"<link\b", page, re.IGNORECASE)
    assert "new Chart" not in page and "window.Chart" not in page


def test_graphiques_dessines_depuis_la_route_des_donnees(page):
    assert "fetch(`/afif/tableau-de-bord/donnees?" in page
    assert "function barres(ind)" in page and "barres(ind)" in page.split("function carte(")[1]
    assert "ind.ventilation" in page
    assert "x.libelle[langue]" in page                          # libellés fr / ar du JSON
    assert 'dir = langue === "ar" ? "rtl" : "ltr"' in page      # les barres suivent le sens de lecture


def test_la_fiche_reste_affichee(page):
    for champ in ("ind.definition[langue]", "ind.calcul[langue]", "ind.sources.map"):
        assert champ in page
    assert "c.append(fiche(ind, T))" in page
