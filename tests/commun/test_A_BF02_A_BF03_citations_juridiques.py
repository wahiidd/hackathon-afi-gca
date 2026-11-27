"""A-BF02 : toute réponse juridique cite le texte, l'article, la version et un lien (aucune réponse non sourcée).
A-BF03 : chaque source est étiquetée : règle légale, contractuelle, procédure interne ou recommandation.

Critère de B03 (plan.md) : une citation sans version est rejetée.
Les numéros qui figurent dans une citation de la réponse (décret 2014-1039, art. 50) sont permis dans le texte ;
un autre numéro d'article est rejeté comme un chiffre inventé.
"""
import json

import pytest

from commun.contrats import Citation, EnveloppeOutil, ReponseAgent
from commun.verificateur import ETIQUETTES_RANG, TableFaits, remplir, verifier

DECRET = "Décret n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics (modifié par le décret n° 2018-416)"


@pytest.fixture
def procedure(racine):
    brut = json.loads((racine / "tests/fixtures/plateforme/procedure_for_amount.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(brut["reponse"]).model_copy(update={"appel_id": "appel-procedure"})


@pytest.fixture
def table(procedure):
    t = TableFaits()
    t.ajouter(procedure, "range_tnd.min", "borne basse, travaux", unite="DT TTC")
    t.ajouter(procedure, "range_tnd.max", "borne haute, travaux", unite="DT TTC")
    return t


def _citation(**champs):
    base = {"citation": DECRET, "article": "50", "version": "consolidée 2018 (résumé du cahier [06])",
            "url": "https://www.lois.tn/doc/16035?text=fr", "verifie": False, "origine": "outil:procedure_for_amount",
            "rang": 1}
    return Citation(**{**base, **champs})


def _juridique(texte, table, procedure, citations, **options):
    reponse = ReponseAgent(texte=texte, faits=table.faits, citations=citations, notes=procedure.notes, source="llm")
    return verifier(reponse, enveloppes=[procedure], message_visiteur="Travaux de 450 000 DT TTC : quelle procédure ?",
                    langue="fr", exiger_citation_juridique=True, **options)


def _texte(table):
    return remplir("[Réglementaire] Art. 50 du décret 2014-1039 : de {F1} à {F2} DT TTC, procédure simplifiée "
                   "(à vérifier sur l'original).", table, "fr")


def test_une_reponse_juridique_complete_passe(table, procedure):
    v = _juridique(_texte(table), table, procedure, [_citation()], exiger_etiquettes=True)
    assert v.ok, v.motifs


@pytest.mark.parametrize("manque", ["version", "article", "url"])
def test_une_citation_incomplete_est_rejetee(table, procedure, manque):
    v = _juridique(_texte(table), table, procedure, [_citation(**{manque: None})])
    assert not v.ok and any(manque in m for m in v.motifs)


def test_une_reponse_juridique_sans_citation_est_rejetee(table, procedure):
    assert not _juridique(_texte(table), table, procedure, []).ok


def test_un_article_absent_des_citations_est_rejete(table, procedure):
    texte = _texte(table).replace("Art. 50", "Art. 72")
    v = _juridique(texte, table, procedure, [_citation()])
    assert not v.ok and any("72" in c for c in v.chiffres_rejetes)


@pytest.mark.parametrize("rang, etiquette", [(1, "[Réglementaire]"), (3, "[Interne AFI]"), (4, "[Contractuel]")])
def test_l_etiquette_du_rang_doit_figurer(table, procedure, rang, etiquette):
    assert ETIQUETTES_RANG[rang] == etiquette
    texte_sans = _texte(table).replace("[Réglementaire] ", "")
    citation = _citation(rang=rang)
    assert not _juridique(texte_sans, table, procedure, [citation], exiger_etiquettes=True).ok
    assert _juridique(f"{etiquette} {texte_sans}", table, procedure, [citation], exiger_etiquettes=True).ok


def test_une_recommandation_est_etiquetee():
    assert "[Recommandation]" in ETIQUETTES_RANG.values()
