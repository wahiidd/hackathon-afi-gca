"""A-BF03 (B34) : chaque affirmation est étiquetée règle légale, doctrine, interne, contractuelle ou recommandation.

Critère du cahier [06] (BF03) : « étiquetage explicite dans les réponses ». Et annexe 3, test de hiérarchie des
sources : le texte réglementaire, le guide ONMP, la note interne et le document contractuel sont distingués.
"""
import pytest

from afif.communication.contrat import RequeteAfif
from afif.juridique.citations import rang
from commun.config import charger_config
from commun.contrats import Passage
from commun.llm.factice import texte
from commun.verificateur.sources import ETIQUETTES_RANG

PRINCIPAL = charger_config(env={}).moteurs.llm.principal.modele
ETIQUETTES = tuple(ETIQUETTES_RANG.values())


def _passage(doc_kind, citation, title=None, url=None):
    return Passage(id=1, doc_kind=doc_kind, text="…", citation=citation, title=title, url=url)


@pytest.mark.parametrize("passage, attendu", [
    (_passage("legal_rule", "Décret n° 2014-1039 du 13 mars 2014 — 72"), 1),
    (_passage("legal_article", "Loi n° 2019-47 — 3"), 1),
    (_passage("official_page", "ONMP — HAICOP — fr › faq-84", url="https://www.marchespublics.gov.tn/fr/faq-84"), 2),
    (_passage("legal_rule", "Tableau de suivi des AO 2026 (version 1.1) — formules de délais — dépouillement"), 3),
    (_passage("legal_rule", "Pénalités de retard — règle appliquée par l'AFI — 1"), 3),
    (_passage("legal_rule", "CCAP du marché n° 12/2025 — 9"), 4),
    (_passage("spec_doc", "06_marches_cahier_des_charges_assistant_ia.md — II"), None),
], ids=["decret", "loi", "onmp", "tableau_afi", "regle_afi", "ccap", "cahier_des_charges"])
def test_rang_de_chaque_source(passage, attendu):
    assert rang(passage) == attendu


def test_reponse_citee_chaque_ligne_du_llm_porte_une_etiquette(fabriquer):
    redaction = ("[Réglementaire] L'article 72 fixe le délai de l'avis de la commission de contrôle.\n"
                 "[Recommandation] Gardez la date du dossier complet.")
    afif, _ = fabriquer({PRINCIPAL: [texte(redaction)]})
    rep = afif.repondre(RequeteAfif(message="Que prévoit l'article 72 ? (cas fictif : version connue)"))
    corps = rep.message.split("Sources citées :")[0]
    lignes = [ln for ln in corps.splitlines() if ln.strip()]
    assert lignes and all(ln.startswith(ETIQUETTES) for ln in lignes)
    assert "- [Réglementaire] Article 72" in rep.message                           # la citation aussi


def test_references_bloquees_et_eclairages_sont_etiquetes(fabriquer):
    afif, _ = fabriquer()
    for message in ("Que dit l'article 72 sur l'avis de la commission de contrôle ?",
                    "Que dit la loi sur le télétravail ?"):
        rep = afif.repondre(RequeteAfif(message=message))
        references = [ln for ln in rep.message.splitlines() if ln.startswith("- ")]
        assert references and all(ln[2:].startswith(ETIQUETTES) for ln in references), rep.message


def test_conflit_des_15_jours_chaque_source_est_interne_afi(fabriquer):
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message="Délai du rapport d'évaluation ? Envoyé en évaluation le 30/11/2026"))
    sources = [ln for ln in rep.message.splitlines() if ln.startswith("- ")]
    assert len(sources) == 2 and all(ln.startswith("- [Interne AFI]") for ln in sources)
    assert "[Réglementaire]" not in rep.message                                     # ni décret, ni article
