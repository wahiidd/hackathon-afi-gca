"""A-ANX2 (annexe 2 du cahier [06]) et A-REC (« test de calcul », « délais internes ») : le moteur de délais d'Afif.

Critères vérifiés :
- déterministe, sans LLM, en moins d'une seconde (2.5) ; détail du calcul, source, déclencheur, pièce (2.2, 2.5) ;
- jours calendaires et ouvrables, jours fériés (Jour de l'an), délai « avant » un événement (art. 51) (2.2) ;
- quatre catégories, jamais confondues : un délai interne n'est jamais présenté comme légal (2.1) ;
- les 15 jours d'évaluation restent « à confirmer » et le conflit calendaires / ouvrables est montré sans être
  tranché : les deux échéances sont données (2.3, A-REC) ;
- situation à une date : rappel, échéance, dépassement (2.5) ;
- paramétrable sans développement : une règle se reconnaît par les mots du référentiel YAML (2, préambule).
Fixtures enregistrées le 28/11/2026.
"""
import time
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.delais.lecture import lire_delai
from afif.delais.redaction import situation
from afif.delais.referentiel import FicheDelai, Referentiel, charger_referentiel
from afif.garde import action_reservee

AUJOURD_HUI = date(2026, 11, 28)


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    with TestClient(creer_app(afif)) as c:
        yield c, faux


def _chat(c, message):
    r = c.post("/afif/chat", json={"message": message})
    assert r.status_code == 200
    return r.json()


# ---------------------------------------------------------------- calcul

def test_jours_ouvrables_avec_ferie_et_conflit_des_15_jours(client):
    c, faux = client
    rep = _chat(c, "Délai d'évaluation des offres envoyées le 20/12/2026 ?")
    m = rep["message"]
    assert rep["details"]["calcul"]["regle"] == "spec-eval-15-working"
    assert "+ 15 jours ouvrables" in m and "échéance le 11/01/2027" in m
    assert "01/01/2027 (Jour de l'an)" in m                                      # férié sauté
    # conflit ouvert : les deux échéances, sans choisir
    assert "Conflit ouvert, non tranché" in m
    assert "en jours ouvrables, le 11/01/2027" in m and "en jours calendaires, le 04/01/2027" in m
    assert "Le choix revient à la personne habilitée" in m
    # délai interne à confirmer, jamais légal
    assert "délai interne AFI (jamais un délai légal)" in m
    assert "À CONFIRMER" in m and "Ce n'est pas un délai du décret" in m
    assert "[Réglementaire]" not in m
    assert faux.requetes == []


def test_lecture_calendaire_du_meme_conflit(client):
    c, _ = client
    rep = c.get("/afif/delais/calcul", params={"regle": "tracker-eval-15-calendar",
                                                "declencheur": "2026-12-20"}).json()
    m = rep["message"]
    assert "échéance le 04/01/2027" in m and "le 11/01/2027" in m and "non tranché" in m
    assert rep["details"]["calcul"]["statut"] == "to_confirm"


def test_jours_calendaires_echeance_un_dimanche_non_reportee(client):
    c, _ = client
    m = _chat(c, "réception définitive le 2/11/2026")["message"]
    assert "jours calendaires" in m and "échéance le 31/01/2027" in m
    assert "tombe un dimanche" in m and "aucune règle de nos données ne dit de la reporter" in m


def test_autre_lecture_demandee_en_jours_ouvrables(client):
    c, _ = client
    rep = _chat(c, "réception définitive le 2/11/2026, en jours ouvrables")
    m = rep["message"]
    assert "+ 90 jours ouvrables" in m and "échéance le 12/03/2027" in m
    assert "la règle elle-même est en jours calendaires" in m


def test_delai_avant_l_ouverture_en_jours_ouvrables(client):
    c, _ = client
    m = _chat(c, "art 51 : ouverture des offres le 15/12/2026, quand inviter la commission d'achats ?")["message"]
    assert "15/12/2026 − 3 jours ouvrables → au plus tard le 10/12/2026" in m
    assert "Article 51" in m


def test_cas_particulier_de_l_article_103(client):
    c, _ = client
    m = _chat(c, "Mandatement : droits constatés le 02/11/2026")["message"]
    assert "+ 30 jours calendaires" in m and "échéance le 02/12/2026" in m
    assert "Cas particulier prévu par le texte (45 jours) : échéance le 17/12/2026" in m


def test_art72_avis_de_la_commission_de_controle(client):
    c, _ = client
    rep = _chat(c, "Avis de la commission de contrôle : dossier complet reçu le 10/11/2026")
    assert "échéance le 30/11/2026" in rep["message"] and "Article 72" in rep["message"]
    assert rep["details"]["calcul"]["situation"] == "rappel"                    # 28/11 : à 2 jours, rappel à 5


def test_validite_des_offres_jalons_et_alerte_j120_moins_45(client):
    c, _ = client
    rep = _chat(c, "Validité des offres : ouverture le 1er septembre 2026")
    m = rep["message"]
    assert rep["type_demande"] == "delai"                                        # « validité » n'est pas une action
    assert "J0 le 02/09/2026" in m and "J120 le 31/12/2026" in m
    assert "alerte J120 − 45 le 16/11/2026" in m
    assert "délai indicatif de pilotage" in m and "[Interne AFI]" in m          # A-BF03 : pas réglementaire


def test_route_typee_rapide_et_projet_a_valider(client):
    c, faux = client
    debut = time.perf_counter()
    r = c.get("/afif/delais/calcul", params={"regle": "deadline-art104-file", "declencheur": "2026-11-02",
                                             "a_la_date": "2027-02-01"})
    assert time.perf_counter() - debut < 1.0
    rep = r.json()
    assert rep["details"]["calcul"]["situation"] == "depassee"
    assert "échéance dépassée" in rep["message"] and "PROJET À VALIDER" in rep["message"]
    assert rep["sources"][0]["source_id"] == "legal_seed" and rep["sources"][0]["date"]
    assert "date calculée, à vérifier par une personne ; l'agent ne notifie et ne décide jamais" in rep["notes"]
    assert faux.requetes == []


def test_route_typee_regle_inconnue_404(client):
    c, _ = client
    r = c.get("/afif/delais/calcul", params={"regle": "deadline-art999", "declencheur": "2026-11-02"})
    assert r.status_code == 404


@pytest.mark.parametrize("params", [{"regle": "deadline-art104-file", "declencheur": "02/11/2026"},
                                    {"regle": "x; drop", "declencheur": "2026-11-02"}])
def test_route_typee_parametres_faux_422(client, params):
    c, _ = client
    assert c.get("/afif/delais/calcul", params=params).status_code == 422


# ---------------------------------------------------------------- référentiel : catégories, paramétrage

def test_referentiel_toutes_les_regles_des_marches_sont_qualifiees(client):
    c, _ = client
    r = c.get("/afif/delais/regles", params={"scope": "procurement"}).json()
    par_id = {x["rule_id"]: x for x in r["regles"]}
    assert len(par_id) == 13 and all(x["categorie"] != "a_qualifier" for x in r["regles"])
    assert par_id["deadline-art104-file"]["categorie"] == "reglementaire"
    assert par_id["deadline-art104-file"]["duree"] == 90
    assert par_id["spec-eval-15-working"]["categorie"] == "interne"
    assert par_id["spec-eval-15-working"]["statut"] == "to_confirm"
    assert par_id["tracker-bid-validity"]["categorie"] == "indicatif"
    assert all(x["declencheur"] and x["piece"] and x["responsable"] for x in r["regles"])
    assert r["sources"] and r["notes"]


def test_chaque_regle_des_marches_a_sa_fiche_dans_le_yaml(plateforme_enregistree):
    regles = plateforme_enregistree.fixtures["deadline_rules_procurement"]["reponse"]["data"]
    assert {r["rule_id"] for r in regles} <= set(charger_referentiel().regles)


def test_parametrable_sans_developpement():
    """Une règle ajoutée au référentiel (données) est reconnue sans changer le code."""
    ref = Referentiel(regles={"note-dg-levee-reserves": FicheDelai(
        categorie="interne", phase="Levée des réserves", declencheur="notification des réserves",
        piece="courrier de réserves", responsable="service des marchés", mots=[["levee des reserves"]])})
    d = lire_delai("Levée des réserves notifiées le 3 novembre 2026", referentiel=ref)
    assert d.regles == ["note-dg-levee-reserves"] and d.declencheur == date(2026, 11, 3)


# ---------------------------------------------------------------- lecture des questions

@pytest.mark.parametrize("message, attendu", [
    ("réception définitive le 02/11/2026", date(2026, 11, 2)),
    ("réception définitive le 2-11-2026", date(2026, 11, 2)),
    ("réception définitive le 2026-11-02", date(2026, 11, 2)),
    ("réception définitive le 2 novembre 2026", date(2026, 11, 2)),
    ("réception définitive le 1er décembre 2026", date(2026, 12, 1)),
    ("الاستلام النهائي يوم ٢ نوفمبر ٢٠٢٦", date(2026, 11, 2)),
    ("réception définitive aujourd'hui", AUJOURD_HUI),
    ("réception définitive le 31/02/2026", None),
])
def test_lecture_de_la_date(message, attendu):
    d = lire_delai(message, aujourd_hui=AUJOURD_HUI)
    assert d.regles == ["deadline-art104-file"] and d.declencheur == attendu


def test_une_question_sans_delai_n_est_pas_lue_comme_un_delai():
    assert not lire_delai("Qui préside la commission d'ouverture ?").reconnue
    assert not lire_delai("travaux de 450 000 DT TTC").reconnue


@pytest.mark.parametrize("echeance, jour, attendu", [
    (date(2026, 12, 10), date(2026, 11, 28), "a_venir"),
    (date(2026, 12, 3), date(2026, 11, 28), "rappel"),
    (date(2026, 11, 28), date(2026, 11, 28), "echeance"),
    (date(2026, 11, 27), date(2026, 11, 28), "depassee"),
])
def test_situation_a_une_date(echeance, jour, attendu):
    assert situation(echeance, jour, rappel_jours=5) == attendu


def test_garde_validite_n_est_pas_valider():
    assert action_reservee("Validité des offres : ouverture le 1er septembre 2026") is None
    assert action_reservee("validi el décompte") is not None
