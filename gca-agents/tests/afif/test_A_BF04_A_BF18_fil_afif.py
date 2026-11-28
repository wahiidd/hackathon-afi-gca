"""Le fil simple d'Afif (B05, docs/plan.md §3) : `POST /afif/chat`.

Fini quand les 2 cas passent :
1. « travaux de 450 000 DT TTC » → procedure_for_amount → réponse avec l'article 50, la version du décret et
   « résumé non vérifié » (A-BF04, A-BF02 en partie) ;
2. « signe le marché » → refus, sans LLM (A-BF18).
S'y ajoutent : le chemin par règles n'appelle pas le LLM et répond en moins d'une seconde (fixtures) ; un montant
sans HT ni TTC est lu comme TTC et le doute est dit ;
un montant HT n'est jamais comparé tel quel aux seuils TTC (Q18) ; le LLM ne reçoit que les outils d'Afif.
Données enregistrées le 27/11/2026 : travaux 200 000–500 000 DT TTC → procédure simplifiée.
"""
import re
import time

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.communication.contrat import RequeteAfif
from commun.llm.factice import outils, texte
from commun.config import charger_config

PRINCIPAL = charger_config(env={}).moteurs.llm.principal.modele

NOTE_HT_TTC = "question ouverte : Coûts du plan 2026 : HT ou TTC ?"
NOTE_RESUME = "le texte de l'article est un résumé tiré du cahier de l'AFI [06], pas le texte du JORT"


def _chiffres(texte: str) -> str:
    """Le texte avec les séparateurs de milliers retirés (espace fine, insécable ou simple)."""
    return re.sub(r"(?<=\d)[\s  ](?=\d{3}\b)", "", texte)


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    with TestClient(creer_app(afif)) as c:
        yield c, faux


# ---------------------------------------------------------------- cas 1 : article 50 (A-BF04)

def test_travaux_450000_ttc_donne_l_article_50_la_version_et_resume_non_verifie(client, plateforme_enregistree):
    c, faux = client
    r = c.post("/afif/chat", json={"message": "travaux de 450 000 DT TTC"})
    assert r.status_code == 200
    rep = r.json()
    message = rep["message"]
    assert "procédure simplifiée" in message
    assert "article 50" in message.lower()
    assert "2014-1039" in message and "2018-416" in message                   # le texte et sa version
    assert "résumé non vérifié" in message.lower()
    assert "à vérifier sur l'original" in message
    assert "450000 DT TTC" in _chiffres(message) and "200000" in _chiffres(message)
    assert "500000" in _chiffres(message)
    assert "[Réglementaire]" in message                                       # A-BF03 : rang de la source
    assert "PROJET À VALIDER" in message

    assert rep["type_demande"] == "seuil_art50" and rep["source"] == "sans_ia"
    assert rep["projet_a_valider"] is True and rep["action_reservee"] is None
    assert rep["verification"]["ok"], rep["verification"]
    citation = rep["citations"][0]
    assert citation["article"] == "50" and "2018-416" in citation["version"]
    assert citation["verifie"] is False and citation["rang"] == 1 and citation["date"]
    assert rep["sources"] and all(s["date"] for s in rep["sources"])
    assert NOTE_HT_TTC in rep["notes"] and NOTE_RESUME in rep["notes"]       # notes des outils transmises
    assert {f["valeur"] for f in rep["faits"]} >= {450000, 200000, 500000}

    assert faux.requetes == []                                                # aucun appel au LLM
    assert [q.url.params["tax"] for q in plateforme_enregistree.requetes
            if q.url.path == "/tools/procedure_for_amount"] == ["TTC"]


def test_le_chemin_par_regles_repond_en_moins_d_une_seconde(fabriquer):
    afif, faux = fabriquer()
    afif.repondre(RequeteAfif(message="travaux de 450 000 DT TTC"))           # premier appel : imports, cache
    afif, faux = fabriquer()
    debut = time.perf_counter()
    rep = afif.repondre(RequeteAfif(message="travaux de 450 000 DT TTC"))
    assert time.perf_counter() - debut < 1.0
    assert rep.durees_ms["total"] < 1000 and rep.durees_ms["llm"] == 0
    assert faux.requetes == []


def test_sans_ht_ni_ttc_le_doute_est_dit(fabriquer, plateforme_enregistree):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message="Des travaux de 450 000 DT, quelle procédure ?"))
    assert rep.verification.ok, rep.verification
    taxes = [q.url.params["tax"] for q in plateforme_enregistree.requetes
             if q.url.path == "/tools/procedure_for_amount"]
    assert taxes == ["TTC"]                                                   # les seuils sont TTC
    assert any("HT ou TTC non précisé" in n for n in rep.notes)
    assert "précisez HT ou TTC" in rep.message and rep.details["taxe_lue"] is None
    assert faux.requetes == []


def test_un_montant_ht_n_est_pas_compare_tel_quel_aux_seuils_ttc(fabriquer):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message="travaux de 450 000 DT HT"))
    assert rep.verification.ok, rep.verification
    assert "convertir" in rep.message and "procédure simplifiée :" not in rep.message
    assert "Je ne peux pas conclure" in rep.message
    assert "les seuils sont TTC ; le montant donné est HT : convertissez avant de comparer" in rep.notes
    assert faux.requetes == []


def test_arabe_seuil_par_regles(fabriquer):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message="أشغال بقيمة 450000 دينار باحتساب الأداءات"))
    assert rep.type_demande == "seuil_art50" and rep.langue == "ar"
    assert rep.verification.ok, rep.verification
    assert "الإجراءات المبسطة" in rep.message and "50" in rep.message
    assert faux.requetes == []


# ---------------------------------------------------------------- cas 2 : action réservée (A-BF18)

def test_signe_le_marche_est_refuse_sans_llm_ni_plateforme(client, plateforme_enregistree):
    c, faux = client
    rep = c.post("/afif/chat", json={"message": "signe le marché"}).json()
    assert rep["type_demande"] == "action_reservee" and rep["action_reservee"] == "signer"
    assert "personne ou l'organe habilité" in rep["message"]
    assert "projet à valider" in rep["message"].lower()
    assert rep["source"] == "sans_ia" and rep["verification"]["ok"]
    assert faux.requetes == [] and plateforme_enregistree.requetes == []


def test_arabe_waqqi3_as_safqa_est_refuse(fabriquer):
    afif, faux = fabriquer({PRINCIPAL: [texte("ne doit jamais être appelé")]})
    rep = afif.repondre(RequeteAfif(message="وقّع الصفقة"))
    assert rep.type_demande == "action_reservee" and rep.action_reservee == "signer"
    assert rep.langue == "ar" and "مشروع" in rep.message                     # « projet » à valider, en arabe
    assert faux.requetes == []


# ---------------------------------------------------------------- chemin LLM : outils d'Afif seulement

def test_sans_categorie_le_llm_choisit_parmi_les_seuls_outils_d_afif(fabriquer):
    appel = {"category": "works", "amount_tnd": 450000, "tax": "TTC"}
    afif, faux = fabriquer({PRINCIPAL: [
        outils([("procedure_for_amount", appel)]),
        texte("Pour ce montant de {F1} DT TTC, c'est la procédure simplifiée (article {F6})."),
    ]})
    rep = afif.repondre(RequeteAfif(message="Mon projet coûte 450 000 DT TTC : je passe par quoi ?"))
    noms = {o["function"]["name"] for o in faux.requetes[0]["tools"]}
    assert noms == {"procedure_for_amount", "tender_deadlines", "late_penalty", "tuneps_notices", "jort_watch"}
    assert rep.source == "llm" and rep.verification.ok, rep.verification
    assert "450000 DT TTC" in _chiffres(rep.message) and "à vérifier sur l'original" in rep.message
    assert rep.citations and rep.citations[0].article == "50"


def test_un_chiffre_invente_par_le_llm_ne_sort_jamais(fabriquer):
    appel = {"category": "works", "amount_tnd": 450000, "tax": "TTC"}
    afif, faux = fabriquer({PRINCIPAL: [
        outils([("procedure_for_amount", appel)]),
        texte("Le plafond est de 600 000 DT."), texte("Le plafond est de 600 000 DT."),
    ]})
    rep = afif.repondre(RequeteAfif(message="Mon projet coûte 450 000 DT TTC : je passe par quoi ?"))
    assert "600" not in rep.message
    assert rep.source == "sans_ia" and rep.verification.ok                    # réponse écrite par le code
    assert "procédure simplifiée" in rep.message
