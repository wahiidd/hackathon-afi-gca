"""A-BF17 (B34) : la version et la date d'effet du texte cité viennent du référentiel ; jamais inventées.

Critère du cahier [06] (BF17) : « historique et validation juridique ». Le « test de version temporelle » de
l'annexe 3 (retrouver la version applicable à la date des faits) est impossible tant que la plateforme n'a pas
les versions du décret (Q15) : ce test prouve qu'Afif ne comble jamais ce vide (version inconnue → réponse
bloquée), et qu'une version connue est citée avec sa date d'effet.
"""
from datetime import date

from afif.juridique.citations import citation_juridique, champs_manquants
from commun.contrats import Passage

BASE = {"id": 7, "doc_kind": "legal_rule", "text": "…", "verified": False,
        "title": "Décret n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics",
        "citation": "Décret n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics — 72"}


def test_version_et_date_d_effet_du_referentiel():
    p = Passage.model_validate(BASE | {"legal_version": "consolidée 2018", "in_force_from": "2018-05-01",
                                       "url": "https://www.example.test/jort"})
    c = citation_juridique(p, {"legal_version": p.legal_version, "in_force_from": p.in_force_from})
    assert c.version == "consolidée 2018 (en vigueur depuis le 01/05/2018)"
    assert c.article == "72" and c.url == "https://www.example.test/jort" and c.rang == 1
    assert champs_manquants(c) == []


def test_version_inconnue_reste_inconnue_meme_avec_une_copie_numerotee():
    p = Passage.model_validate(BASE | {"legal_version": None, "stored_revision": 3, "stored_from": "2026-11-27"})
    c = citation_juridique(p, {"legal_version": p.legal_version, "in_force_from": p.in_force_from})
    assert c.version is None and "version" in champs_manquants(c)


def test_un_emplacement_qui_n_est_pas_un_lien_n_est_pas_cite_comme_lien():
    p = Passage.model_validate(BASE | {"url": "JORT; summary source: resources/fr/06_marches_cahier.md"})
    c = citation_juridique(p, {"legal_version": "v1", "in_force_from": date(2018, 5, 1)})
    assert c.url is None and champs_manquants(c) == ["lien"]


def test_annexe_3_version_temporelle_impossible_aujourd_hui_donc_bloquee(fabriquer):
    from afif.communication.contrat import RequeteAfif
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message="Que dit l'article 72 sur l'avis de la commission de contrôle ?"))
    assert rep.details["statut_juridique"] == "bloquee"
    assert "version : inconnue" in rep.message
