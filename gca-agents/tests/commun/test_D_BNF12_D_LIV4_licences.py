"""D-BNF12, D-LIV4 : la licence et le coût de chaque modèle, voix, moteur, bibliothèque et jeu de données sont
déclarés (docs/modeles_licences.md), et la liste reste complète quand la configuration ou les dépendances changent.

Critère du cahier [01] (BNF12) : « Licence et coût de chaque API ou modèle connus et déclarés ; liste complète dans
les livrables ».
"""
from outils.licences import dependances_agents, ecarts, lire_document, modeles_configures

DOC = lire_document()


def test_le_document_est_complet_et_juste():
    assert ecarts(DOC) == []


def test_chaque_modele_et_voix_de_la_configuration_a_sa_licence_et_son_cout():
    noms = modeles_configures()
    assert "qwen3:14b" in noms and "bge-m3" in noms and "ar_JO-kareem-medium" in noms
    for nom in noms:
        colonnes = DOC[nom]
        assert colonnes[2] and "€" in colonnes[3], nom


def test_les_dependances_des_agents_sont_listees():
    assert {"pydantic", "fastapi", "psycopg", "pytest"} <= set(dependances_agents())


def test_les_licences_restrictives_sont_signalees():
    """Voix turque non commerciale et voix Lessac de recherche : signalées pour la mise en production."""
    for voix in ("tr_TR-dfki-medium", "en_US-lessac-medium", "ar_JO-kareem-medium"):
        assert "⚠" in " ".join(DOC[voix]), voix
    assert "⚠" in " ".join(DOC["pymupdf"])


def test_un_element_oublie_est_detecte():
    sans_qwen = {k: v for k, v in DOC.items() if k != "qwen3:14b"}
    assert any("qwen3:14b" in m for m in ecarts(sans_qwen))
    faux = {**DOC, "httpx": [c if i != 2 else "MIT" for i, c in enumerate(DOC["httpx"])]}
    assert any(m.startswith("httpx : licence écrite") for m in ecarts(faux))


def test_aucun_service_payant():
    """Contrainte n° 1 : aucune API d'IA en ligne ; tout coûte 0 € en licence."""
    for element, colonnes in DOC.items():
        couts = [c for c in colonnes if "€" in c]
        assert all(c.startswith("0 €") for c in couts), element
