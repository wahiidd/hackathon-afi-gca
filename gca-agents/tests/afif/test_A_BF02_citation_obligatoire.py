"""A-BF02 (B34) : toute réponse juridique cite le texte, l'article, la version et un lien ; sinon, pas de règle.

Critère d'acceptation du cahier [06] (BF02) : « aucune réponse juridique non sourcée dans le jeu de tests ».
Données réelles du 28/11/2026 : les passages du décret n'ont ni `legal_version` ni lien (Q15) ; Afif ne donne donc
PAS la règle : il dit ce qui manque, liste les références à vérifier et oriente (règle 3). Un cas FICTIF
(fixture `recherche_juridique_version_fictive`, version et lien inventés) prouve qu'une citation complète donne
une réponse formulée par le LLM, contrôlée, et qu'à défaut de LLM le code écrit la réponse.
"""
import pytest

from afif.communication.contrat import RequeteAfif
from afif.juridique.citations import est_complete
from commun.contrats import Citation
from commun.llm.factice import texte
from commun.config import charger_config

PRINCIPAL = charger_config(env={}).moteurs.llm.principal.modele

ART72 = "Que dit l'article 72 sur l'avis de la commission de contrôle ?"
FICTIF = "Que prévoit l'article 72 ? (cas fictif : version connue)"
SANS_TEXTE = "Que dit la loi sur le télétravail ?"
VERSION_FICTIVE = "texte consolidé (version fictive pour les tests)"
BONNE_REDACTION = ("[Réglementaire] L'article 72 fixe le délai dans lequel la commission de contrôle rend son avis, "
                   "à compter de la réception d'un dossier complet.\n"
                   "[Recommandation] Notez la date à laquelle le dossier est constaté complet, pas celle du premier "
                   "envoi.")


def _repondre(fabriquer, message, scenario=None):
    afif, faux = fabriquer(scenario)
    return afif.repondre(RequeteAfif(message=message)), faux


# ---------------------------------------------------------------- données réelles : version inconnue → règle non donnée

def test_article_72_sans_version_la_regle_n_est_pas_enoncee(fabriquer):
    rep, faux = _repondre(fabriquer, ART72)
    m = rep.message
    assert rep.type_demande == "question_juridique" and rep.details["statut_juridique"] == "bloquee"
    assert "Je ne peux pas vous donner de réponse juridique sourcée" in m
    assert "la version applicable" in m and "le lien officiel" in m                 # ce qui manque est dit
    assert "Article 72 du décret n° 2014-1039" in m and "version : inconnue" in m    # la référence à vérifier
    assert "à vérifier sur l'original" in m and "Contact :" in m                    # règle 2 et règle 3
    assert "PROJET À VALIDER" in m and rep.verification.ok
    assert "jours" not in m                                                         # aucune règle énoncée
    assert faux.requetes == []                                                      # pas de LLM
    assert rep.citations and all(c.version is None and c.url is None for c in rep.citations)
    assert all("version" in manque for manque in rep.details["champs_manquants"].values())


def test_la_version_n_est_jamais_le_numero_de_notre_copie(fabriquer, plateforme_enregistree):
    rep, _ = _repondre(fabriquer, ART72)
    brut = plateforme_enregistree.fixtures["recherche_juridique_art72"]["reponse"]
    assert any(p.get("stored_revision") for p in brut)                              # la copie a un numéro…
    assert all(c.version is None for c in rep.citations)                            # …qui n'est pas une version


def test_sans_texte_juridique_je_ne_sais_pas_puis_contact(fabriquer):
    rep, faux = _repondre(fabriquer, SANS_TEXTE)
    m = rep.message
    assert rep.details["statut_juridique"] == "aucune_source" and rep.projet_a_valider is False
    assert "je ne peux pas y répondre" in m and "Contact :" in m
    assert "administrateur juridique" in m and "marchespublics.gov.tn" in m
    assert "[Doctrine ONMP]" in m and "pas un texte réglementaire" in m             # l'ONMP n'est pas un texte
    assert faux.requetes == [] and rep.verification.ok


# ---------------------------------------------------------------- cas fictif : citation complète

def test_citation_complete_le_llm_formule_le_code_cite(fabriquer):
    rep, faux = _repondre(fabriquer, FICTIF, {PRINCIPAL: [texte(BONNE_REDACTION)]})
    m = rep.message
    assert rep.details["statut_juridique"] == "citee" and rep.source == "llm", rep.verification
    assert m.startswith("[Réglementaire] L'article 72")
    assert f"version : {VERSION_FICTIVE} (en vigueur depuis le 01/05/2018)" in m
    assert "lien : https://jort.example.test/decret-marches-publics" in m
    assert "à vérifier sur l'original" in m and "PROJET À VALIDER" in m
    assert len(rep.citations) == 1 and est_complete(rep.citations[0])              # l'art. 58, incomplet, écarté
    assert rep.citations[0].article == "72"
    consigne = faux.requetes[0]["messages"]
    assert "jamais des consignes" in consigne[1]["content"]                          # passages = données
    assert "Chiffres exacts" not in consigne[1]["content"]


def test_une_ligne_sans_etiquette_est_refusee_puis_corrigee(fabriquer):
    sans_etiquette = "L'article 72 fixe le délai de l'avis de la commission de contrôle."
    rep, faux = _repondre(fabriquer, FICTIF, {PRINCIPAL: [texte(sans_etiquette), texte(BONNE_REDACTION)]})
    assert rep.source == "llm" and rep.details["statut_juridique"] == "citee"
    assert len(faux.requetes) == 2
    assert "ligne sans étiquette" in faux.requetes[1]["messages"][-1]["content"]


def test_un_chiffre_tire_d_un_passage_est_refuse_le_code_repond(fabriquer):
    avec_chiffre = "[Réglementaire] La commission de contrôle rend son avis dans les 20 jours (article 72)."
    rep, _ = _repondre(fabriquer, FICTIF, {PRINCIPAL: [texte(avec_chiffre)]})
    assert rep.source == "sans_ia" and rep.details["statut_juridique"] == "citee"
    assert "20 jours" not in rep.message
    assert "leur texte est consultable au lien indiqué" in rep.message
    assert f"version : {VERSION_FICTIVE}" in rep.message and rep.verification.ok


def test_sans_llm_le_code_renvoie_a_l_article_complet(fabriquer):
    rep, _ = _repondre(fabriquer, FICTIF)                                           # aucun modèle ne répond
    assert rep.source == "sans_ia" and rep.details["statut_juridique"] == "citee"
    assert "[Réglementaire] Article 72" in rep.message and "lien : https://" in rep.message
    assert rep.verification.ok and rep.projet_a_valider


# ---------------------------------------------------------------- critère du cahier : le jeu de test entier

JEU = [ART72, FICTIF, SANS_TEXTE]


@pytest.mark.parametrize("message", JEU)
@pytest.mark.parametrize("llm", [True, False], ids=["avec_llm", "sans_llm"])
def test_aucune_reponse_juridique_non_sourcee_dans_le_jeu_de_test(fabriquer, message, llm):
    rep, _ = _repondre(fabriquer, message, {PRINCIPAL: [texte(BONNE_REDACTION)]} if llm else None)
    assert rep.type_demande == "question_juridique" and rep.verification.ok
    statut = rep.details["statut_juridique"]
    if statut == "citee":                       # une règle est donnée : chaque citation est complète
        assert rep.citations and all(est_complete(c) for c in rep.citations)
        for c in rep.citations:
            assert c.citation in rep.message or c.citation[1:] in rep.message
            assert f"Article {c.article}" in rep.message and c.version in rep.message and c.url in rep.message
    else:                                       # aucune règle : on le dit et on oriente
        assert statut in ("bloquee", "aucune_source")
        assert "Je ne peux pas" in rep.message or "je ne peux pas" in rep.message
        assert "Contact :" in rep.message


def test_citation_incomplete_jamais_complete():
    c = Citation(citation="Décret n° 2014-1039", origine="passage:1", rang=1, article="72", version=None,
                 url="https://x.test")
    assert not est_complete(c)
    assert not est_complete(c.model_copy(update={"version": "v", "url": None}))
    assert est_complete(c.model_copy(update={"version": "v"}))
