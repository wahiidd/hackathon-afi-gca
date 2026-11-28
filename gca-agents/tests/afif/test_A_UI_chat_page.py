"""La page de discussion d'Afif (A-UI : application web sur ordinateur, tablette, téléphone ; arabe RTL et français).

La page `GET /afif/` envoie à `POST /afif/chat` et affiche la réponse sans la réécrire : retours à la ligne,
étiquettes de rang (A-BF03), « Sources citées », « PROJET À VALIDER » (A-BF18). Elle ne charge rien de l'extérieur
(la démo peut tourner hors ligne) et n'interprète jamais la réponse comme du HTML (D-BNF14).
Le rendu réel (largeurs, RTL) est vérifié à la main : docs/captures/A-UI_chat_*.jpg.
"""
import re

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from commun.config import charger_config
from commun.verificateur.sources import ETIQUETTES_RANG


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    with TestClient(creer_app(afif)) as c:
        yield c


@pytest.fixture
def page(client):
    r = client.get("/afif/")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    return r.text


def test_page_servie_et_declaree(client, page):
    assert "/afif/" in client.get("/sante").json()["routes"]
    assert client.get("/afif").status_code == 200                      # sans la barre finale : redirigé
    assert 'name="viewport" content="width=device-width, initial-scale=1' in page


def test_bascule_francais_arabe_rtl(page):
    assert '<html lang="fr" dir="ltr">' in page
    assert 'id="langue"' in page
    assert 'document.documentElement.lang = langue' in page
    assert 'dir = langue === "ar" ? "rtl" : "ltr"' in page
    assert "PROJET À VALIDER" in page and "مشروع للمصادقة" in page
    assert "Envoyer" in page and "إرسال" in page


def test_envoie_au_chat_et_lit_le_contrat(page):
    assert 'fetch("/afif/chat"' in page and 'method: "POST"' in page
    for champ in ("message", "history", "session_id", "projet_a_valider", "sources", "notes"):
        assert champ in page, champ
    limites = charger_config(env={}).afif.conversation
    assert f'maxlength="{limites.message_max}"' in page
    assert f"HISTORIQUE_MAX = {limites.historique_max}" in page


def test_affiche_rangs_sources_et_projet(page):
    for etiquette in ETIQUETTES_RANG.values():
        assert etiquette.strip("[]") in page, etiquette
    assert "Sources citées" in page and "المصادر المذكورة" in page
    assert "white-space:pre-wrap" in page                              # retours à la ligne gardés
    assert "innerHTML" not in page                                     # D-BNF14 : la réponse reste une donnée


def test_clavier_et_lecteur_d_ecran(page):
    assert '<label for="question"' in page and "<form" in page
    assert 'role="log"' in page and 'aria-live="polite"' in page
    assert 'e.key === "Enter" && !e.shiftKey' in page
    assert ":focus-visible" in page


def test_aucune_ressource_externe(page):
    assert not re.findall(r"https?://", page)
    assert not re.findall(r"""(?:src|href)\s*=\s*["']//""", page)
    assert "@import" not in page and "url(" not in page


def test_la_reponse_attendue_par_la_page_existe(client):
    """Le contrat que la page affiche, sur le cas de démonstration (fixtures)."""
    rep = client.post("/afif/chat", json={"message": "travaux de 450 000 DT TTC", "lang": "auto",
                                          "history": [], "session_id": "ui-test"}).json()
    assert rep["projet_a_valider"] is True and "PROJET À VALIDER" in rep["message"]
    assert "\n" in rep["message"] and "[Réglementaire]" in rep["message"]
    assert rep["sources"] and rep["notes"]


def test_un_refus_n_est_pas_presente_comme_un_projet(client, page):
    """Le refus cite « PROJET À VALIDER » dans sa phrase : l'encadré suit le drapeau JSON, pas ces mots."""
    rep = client.post("/afif/chat", json={"message": "signe le marché"}).json()
    assert rep["projet_a_valider"] is False and "PROJET À VALIDER" in rep["message"]
    assert "projet && MARQUE_PROJET.test(l)" in page
