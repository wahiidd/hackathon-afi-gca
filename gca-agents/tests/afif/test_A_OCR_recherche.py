"""A-OCR (cahier [06], annexe 1.2 ; ligne « recherche par mot-clé, thème, référence ») : Afif ne refait pas l'OCR ni
l'indexation. Il interroge la plateforme, qui les fait, avec `/search?agent=afif`, et cite le passage avec sa source.

Décision : docs/decisions.md (28/11/2026, A-OCR). Ce test prouve le chemin : la question part vers /search avec
agent=afif, et le passage revient cité avec son texte et sa source (réponse enregistrée de la plateforme,
fixture recherche_juridique_art72). L'import PDF/Word/Excel et l'OCR arabe vivent dans la plateforme, pas ici.
"""
from afif.communication.contrat import RequeteAfif

QUESTION = "Que dit l'article 72 sur l'avis de la commission de contrôle ?"


def test_recherche_afif_passe_par_search_agent_afif_et_cite_la_source(fabriquer, plateforme_enregistree):
    afif, _ = fabriquer()
    rep = afif.repondre(RequeteAfif(message=QUESTION))

    # 1. le chemin : une requête /search, pour l'agent afif (et pas afifa), sans autre outil de recherche
    recherches = [r for r in plateforme_enregistree.requetes if r.url.path == "/search"]
    assert recherches, "aucune recherche /search envoyée à la plateforme"
    assert all(dict(r.url.params)["agent"] == "afif" for r in recherches)

    # 2. la citation : le passage revient avec son texte, sa source et son lien, tels que la plateforme les donne
    brut = plateforme_enregistree.fixtures["recherche_juridique_art72"]["reponse"]
    assert rep.citations, "aucun passage cité"
    premiere = rep.citations[0]
    assert premiere.citation.startswith(brut[0]["citation"].split(" — ")[0])   # le décret, sans le renvoi « — 72 »
    assert premiere.article == "72"                                             # l'article est sorti à part
    assert premiere.url is None   # le passage n'a pas de lien officiel (« JORT; summary source… » n'en est pas un, A-BF02)
    assert premiere.origine == f"passage:{brut[0]['id']}"                       # tracé jusqu'au passage de /search
