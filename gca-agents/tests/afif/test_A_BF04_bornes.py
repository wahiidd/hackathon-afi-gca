"""A-BF04 (B31) : article 50, chaque catégorie et chaque borne (critère d'acceptation du cahier [06]).

Pour les 4 catégories : min − 1 (sous la fourchette), min et max (procédure simplifiée : bornes comprises),
max + 1 (appel d'offres). Par `POST /afif/chat`, chemin par règles, sans LLM.
Fourchettes enregistrées le 28/11/2026 (TTC) : travaux 200 000–500 000 ; études et fournitures informatiques
100 000–200 000 ; autres fournitures 100 000–300 000 ; autres études 50 000–100 000.
"""
import re

import pytest

from afif.communication.contrat import RequeteAfif

BORNES = {"works": (200000, 500000), "it_studies_supplies": (100000, 200000),
          "supplies_other": (100000, 300000), "studies_other": (50000, 100000)}
MOTS = {"works": "travaux", "it_studies_supplies": "études informatiques", "supplies_other": "fournitures",
        "studies_other": "études"}
ATTENDU = {"below_simplified_range": "montant sous la fourchette de la procédure simplifiée",
           "simplified": "procédure simplifiée", "call_for_tenders": "appel d'offres"}
CAS = [(c, m, p) for c, (mini, maxi) in BORNES.items()
       for m, p in ((mini - 1, "below_simplified_range"), (mini, "simplified"), (maxi, "simplified"),
                    (maxi + 1, "call_for_tenders"))]


def _chiffres(texte: str) -> str:
    return re.sub(r"(?<=\d)[\s  ](?=\d{3}\b)", "", texte)


@pytest.mark.parametrize("categorie,montant,procedure", CAS, ids=[f"{c}-{m}" for c, m, _ in CAS])
def test_chaque_categorie_et_chaque_borne_de_l_article_50(fabriquer, plateforme_enregistree, categorie, montant,
                                                          procedure):
    afif, faux = fabriquer()
    rep = afif.repondre(RequeteAfif(message=f"{MOTS[categorie]} de {montant} DT TTC"))
    assert rep.type_demande == "seuil_art50" and rep.source == "sans_ia", rep.message
    assert rep.details["categorie"] == categorie
    assert rep.details["procedure"] == procedure
    assert ATTENDU[procedure] in rep.message
    assert f"{montant} DT TTC" in _chiffres(rep.message)
    assert "Article 50" in rep.message and "PROJET À VALIDER" in rep.message
    assert rep.verification.ok and rep.projet_a_valider
    assert faux.requetes == []                                                 # aucun appel au LLM
    assert [q.url.params["tax"] for q in plateforme_enregistree.requetes
            if q.url.path == "/tools/procedure_for_amount"] == ["TTC"]
