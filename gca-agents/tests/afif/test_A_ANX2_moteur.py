"""A-ANX2 (annexe 2 du cahier [06], 13.3 « Délais ») : le moteur de règles lit le référentiel YAML, sans développement.

Critères vérifiés :
- une règle AJOUTÉE au seul fichier YAML (unité, décompte, déclencheur, catégorie, source, statut) est calculée et
  sourcée, sans changer le code ni la plateforme (préambule de l'annexe 2 : « paramétrable sans développement ») ;
- le détail du calcul est toujours donné : date du déclencheur, unité, jours exclus avec leur raison, résultat (2.2) ;
- une règle connue de la plateforme reste calculée par la plateforme (outil `deadline`) : le YAML ne la remplace pas ;
- reconstitution à une date (Q5) : la situation (à venir, échue, en retard) est calculée à cette date, avec la
  version de la règle valable alors ; sans historique dans le référentiel, Afif le dit et ne devine pas ;
- une règle interne sans note datée reste « À CONFIRMER » et n'est jamais présentée comme réglementaire (2.1, 2.3).
"""
from datetime import date

import pytest
import yaml
from fastapi.testclient import TestClient
from pydantic import ValidationError

from afif.api import creer_app
from afif.delais import moteur, referentiel as module_referentiel
from afif.delais.referentiel import FICHIER, Referentiel, charger_referentiel

AUJOURD_HUI = date(2026, 11, 28)

REGLE_LEVEE = {
    "categorie": "interne", "phase": "Levée des réserves", "declencheur": "notification des réserves",
    "piece": "courrier de notification des réserves", "responsable": "service des marchés",
    "mots": [["levee des reserves"]],
    "calcul": [{"resume": "Levée des réserves ≤ 10 jours", "duree": 10, "unite": "calendar", "sens": "after",
                "decompte": "jour_declencheur_exclu", "statut": "to_confirm",
                "source": {"document": "Note de la Direction générale sur la levée des réserves (non fournie)"}}],
}
REGLE_OUVRABLE = {
    "categorie": "contractuel", "phase": "Exécution", "declencheur": "réception de la mise en demeure",
    "piece": "accusé de réception de la mise en demeure", "responsable": "titulaire du marché",
    "calcul": [{"resume": "Réponse à la mise en demeure ≤ 5 jours ouvrables", "duree": 5, "unite": "working",
                "statut": "active", "source": {"document": "CCAP type des marchés de travaux de l'AFI",
                                               "article": "12", "date": "2025-01-15"}}],
}
REGLE_VERSIONNEE = {
    "categorie": "contractuel", "phase": "Exécution", "declencheur": "ordre de service",
    "piece": "ordre de service daté", "responsable": "maître d'œuvre",
    "calcul": [
        {"resume": "Démarrage ≤ 30 jours", "duree": 30, "unite": "calendar", "statut": "active",
         "valide_au": "2026-06-30", "source": {"document": "CCAP type, version 2025", "date": "2025-01-15"}},
        {"resume": "Démarrage ≤ 20 jours", "duree": 20, "unite": "calendar", "statut": "active",
         "valide_du": "2026-07-01", "source": {"document": "CCAP type, version 2026", "date": "2026-07-01"}},
    ],
}


def _ecrire(tmp_path, regles: dict, **entete) -> Referentiel:
    donnees = yaml.safe_load(FICHIER.read_text(encoding="utf-8"))
    donnees["regles"].update(regles)
    donnees.update(entete)
    chemin = tmp_path / "referentiel_delais.yaml"
    chemin.write_text(yaml.safe_dump(donnees, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return chemin


@pytest.fixture
def referentiel_temporaire(tmp_path, monkeypatch, plateforme_enregistree):
    """Écrit un référentiel temporaire (copie du vrai + règles ajoutées) et le branche à la place du vrai."""
    def _brancher(regles: dict, **entete):
        chemin = _ecrire(tmp_path, regles, **entete)
        monkeypatch.setattr(module_referentiel, "FICHIER", chemin)
        # la plateforme ne connaît pas ces règles : elle répond « unknown deadline rule » (comme en vrai)
        for rule_id in regles:
            for jour in ("2026-11-03", "2026-12-30", "2026-05-01", "2026-12-01"):
                plateforme_enregistree.fixtures[f"inconnue-{rule_id}-{jour}"] = {
                    "chemin": "/tools/deadline", "params": {"rule_id": rule_id, "trigger_date": jour},
                    "statut": 400, "reponse": {"detail": f"unknown deadline rule: {rule_id} (see the deadline_rules tool)"}}
        return chemin
    yield _brancher


@pytest.fixture
def client(fabriquer):
    afif, faux = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    with TestClient(creer_app(afif)) as c:
        yield c, faux


def _calcul(c, **params):
    r = c.get("/afif/delais/calcul", params=params)
    assert r.status_code == 200, r.text
    return r.json()


# ---------------------------------------------------------------- paramétrable sans développement

def test_regle_ajoutee_au_seul_yaml_est_calculee_et_sourcee(referentiel_temporaire, client):
    referentiel_temporaire({"note-dg-levee-reserves": REGLE_LEVEE})
    c, faux = client
    rep = _calcul(c, regle="note-dg-levee-reserves", declencheur="2026-11-03")
    m = rep["message"]
    assert "03/11/2026 + 10 jours calendaires" in m and "échéance le 13/11/2026" in m
    assert "notification des réserves" in m and "courrier de notification des réserves" in m
    # interne, à confirmer, jamais réglementaire
    assert "délai interne AFI (jamais un délai légal)" in m and "À CONFIRMER" in m
    assert "[Réglementaire]" not in m and "[Interne AFI]" in m
    # sourcé : le document du référentiel et le fichier lui-même, avec sa date
    assert "Note de la Direction générale sur la levée des réserves" in m
    assert "référentiel des délais d'Afif" in m
    assert rep["sources"][0]["source_id"] == moteur.SOURCE_REFERENTIEL and rep["sources"][0]["date"]
    assert rep["verification"]["ok"] and "PROJET À VALIDER" in m
    assert rep["details"]["calcul"]["categorie"] == "interne"
    assert rep["details"]["calcul"]["statut"] == "to_confirm"
    assert faux.requetes == []                                                  # aucun LLM


def test_regle_ajoutee_reconnue_dans_le_chat(referentiel_temporaire, client):
    referentiel_temporaire({"note-dg-levee-reserves": REGLE_LEVEE})
    c, _ = client
    rep = c.post("/afif/chat", json={"message": "Levée des réserves notifiées le 3 novembre 2026"}).json()
    assert rep["type_demande"] == "delai"
    assert "échéance le 13/11/2026" in rep["message"]


def test_regle_ajoutee_listee_dans_le_referentiel(referentiel_temporaire, client):
    referentiel_temporaire({"note-dg-levee-reserves": REGLE_LEVEE})
    c, _ = client
    r = c.get("/afif/delais/regles", params={"scope": "procurement"}).json()
    ligne = next(x for x in r["regles"] if x["rule_id"] == "note-dg-levee-reserves")
    assert ligne["duree"] == 10 and ligne["unite"] == "calendar" and ligne["categorie"] == "interne"
    assert ligne["statut"] == "to_confirm" and ligne["document"].startswith("Note de la Direction")


def test_modifier_une_regle_dans_le_yaml_change_le_calcul(referentiel_temporaire, client):
    """Changer la durée dans le fichier suffit : pas de code, pas de redémarrage."""
    referentiel_temporaire({"note-dg-levee-reserves": REGLE_LEVEE})
    c, _ = client
    assert "échéance le 13/11/2026" in _calcul(c, regle="note-dg-levee-reserves", declencheur="2026-11-03")["message"]
    modifiee = {**REGLE_LEVEE, "calcul": [{**REGLE_LEVEE["calcul"][0], "duree": 15,
                                           "resume": "Levée des réserves ≤ 15 jours"}]}
    referentiel_temporaire({"note-dg-levee-reserves": modifiee})
    assert "échéance le 18/11/2026" in _calcul(c, regle="note-dg-levee-reserves", declencheur="2026-11-03")["message"]


def test_une_regle_de_la_plateforme_reste_calculee_par_la_plateforme(client, plateforme_enregistree):
    c, _ = client
    rep = _calcul(c, regle="deadline-art104-file", declencheur="2026-11-02")
    assert rep["sources"][0]["source_id"] == "legal_seed"
    assert any(r.url.path == "/tools/deadline" for r in plateforme_enregistree.requetes)


# ---------------------------------------------------------------- détail du calcul

def test_jours_ouvrables_detail_complet_avec_ferie_du_referentiel(referentiel_temporaire, client):
    referentiel_temporaire({"ccap-mise-en-demeure": REGLE_OUVRABLE},
                           jours_feries={"2027-01-01": "Jour de l'an"}, jours_feries_complets_pour=[2026, 2027])
    c, _ = client
    rep = _calcul(c, regle="ccap-mise-en-demeure", declencheur="2026-12-30")
    m = rep["message"]
    # 31/12 (1), 01/01 férié, 02-03/01 week-end, 04 (2), 05 (3), 06 (4), 07 (5)
    assert "30/12/2026 + 5 jours ouvrables" in m and "échéance le 07/01/2027" in m
    assert "01/01/2027 (Jour de l'an)" in m
    exclus = rep["details"]["calcul"]["detail"]["skipped"]
    assert {"day": "2027-01-02", "reason": "saturday"} in exclus
    assert {"day": "2027-01-03", "reason": "sunday"} in exclus
    assert {"day": "2027-01-01", "reason": "holiday: Jour de l'an"} in exclus
    assert rep["details"]["calcul"]["detail"]["days_counted"] == 5
    assert "Article 12" not in m or "CCAP" in m                                 # contractuel : pas d'« Article » de décret
    assert "[Contractuel]" in m or "contractuel" in m


def test_jours_feries_inconnus_signales_jamais_devines(referentiel_temporaire, client):
    referentiel_temporaire({"ccap-mise-en-demeure": REGLE_OUVRABLE})
    c, _ = client
    rep = _calcul(c, regle="ccap-mise-en-demeure", declencheur="2026-12-30")
    assert any("jours fériés" in n and "à vérifier" in n for n in rep["notes"])


def test_calcul_pur_deterministe_et_avant_un_evenement():
    ref = Referentiel.model_validate({"regles": {"r-avant": {
        "categorie": "contractuel", "phase": "p", "declencheur": "ouverture", "piece": "avis", "responsable": "s",
        "calcul": [{"resume": "r", "duree": 3, "unite": "working", "sens": "before", "statut": "active",
                    "source": {"document": "CCAP"}}]}}})
    a = moteur.enveloppe_calcul(ref, "r-avant", date(2026, 12, 15), None, AUJOURD_HUI, AUJOURD_HUI)
    b = moteur.enveloppe_calcul(ref, "r-avant", date(2026, 12, 15), None, AUJOURD_HUI, AUJOURD_HUI)
    assert a.data == b.data
    assert a.data["due_date"] == "2026-12-10"                                   # 14, 11, 10 (12-13 : week-end)
    assert a.data["direction"] == "before"


def test_jour_du_declencheur_compte_si_le_referentiel_le_dit():
    ref = Referentiel.model_validate({"regles": {"r": {
        "categorie": "contractuel", "phase": "p", "declencheur": "d", "piece": "x", "responsable": "s",
        "calcul": [{"resume": "r", "duree": 10, "unite": "calendar", "decompte": "jour_declencheur_inclus",
                    "statut": "active", "source": {"document": "CCAP"}}]}}})
    env = moteur.enveloppe_calcul(ref, "r", date(2026, 11, 3), None, AUJOURD_HUI, AUJOURD_HUI)
    assert env.data["due_date"] == "2026-11-12"


# ---------------------------------------------------------------- reconstitution à une date (Q5)

@pytest.mark.parametrize("a_la_date, echeance, situation", [
    ("2026-05-15", "31/05/2026", "a_venir"),     # version 2025 : 30 jours
    ("2026-05-31", "31/05/2026", "echeance"),
    ("2026-06-10", "31/05/2026", "depassee"),
    ("2026-07-15", "21/05/2026", "depassee"),     # version 2026 : 20 jours
])
def test_reconstitution_avec_la_version_de_la_regle_a_cette_date(referentiel_temporaire, client, a_la_date,
                                                                   echeance, situation):
    referentiel_temporaire({"ccap-demarrage": REGLE_VERSIONNEE})
    c, _ = client
    rep = _calcul(c, regle="ccap-demarrage", declencheur="2026-05-01", a_la_date=a_la_date)
    assert f"échéance le {echeance}" in rep["message"]
    assert rep["details"]["calcul"]["situation"] == situation
    assert "Reconstitution à la date demandée" in rep["message"]
    assert "version de la règle valable" in rep["message"]


def test_reconstitution_sans_historique_le_dit(client):
    c, _ = client
    rep = _calcul(c, regle="deadline-art104-file", declencheur="2026-11-02", a_la_date="2027-02-01")
    assert "historique de cette règle n'est pas connu" in rep["message"]
    assert rep["details"]["calcul"]["situation"] == "depassee"


def test_pas_de_ligne_de_reconstitution_a_la_date_du_jour(client):
    c, _ = client
    rep = _calcul(c, regle="deadline-art104-file", declencheur="2026-11-02")
    assert "Reconstitution" not in rep["message"]


def test_aucune_version_connue_a_cette_date_aucun_chiffre(referentiel_temporaire, client):
    sans_debut = {**REGLE_VERSIONNEE, "calcul": [REGLE_VERSIONNEE["calcul"][1]]}   # valable depuis le 01/07/2026
    referentiel_temporaire({"ccap-demarrage": sans_debut})
    c, _ = client
    rep = _calcul(c, regle="ccap-demarrage", declencheur="2026-05-01", a_la_date="2026-05-15")
    assert "aucune version de cette règle" in rep["message"]
    assert "échéance le" not in rep["message"] and not rep["projet_a_valider"]


# ---------------------------------------------------------------- règles internes

def test_regle_interne_sans_note_datee_ne_peut_pas_etre_en_vigueur():
    with pytest.raises(ValidationError, match="À CONFIRMER"):
        Referentiel.model_validate({"regles": {"r": {
            "categorie": "interne", "phase": "p", "declencheur": "d", "piece": "x", "responsable": "s",
            "calcul": [{"resume": "r", "duree": 15, "unite": "working", "statut": "active",
                        "source": {"document": "Note DG (non fournie)"}}]}}})


def test_les_15_jours_de_la_note_dg_restent_internes_et_a_confirmer(client):
    c, _ = client
    rep = _calcul(c, regle="spec-eval-15-working", declencheur="2026-12-20")
    assert rep["details"]["calcul"]["categorie"] == "interne"
    assert rep["details"]["calcul"]["statut"] == "to_confirm"
    assert "[Réglementaire]" not in rep["message"]


def test_un_resume_qui_contredit_la_duree_est_refuse():
    with pytest.raises(ValidationError, match="différent de la durée"):
        Referentiel.model_validate({"regles": {"r": {**REGLE_LEVEE, "calcul": [
            {**REGLE_LEVEE["calcul"][0], "duree": 15}]}}})


def test_le_vrai_referentiel_se_charge():
    ref = charger_referentiel()
    assert ref.regles["spec-eval-15-working"].categorie == "interne"
