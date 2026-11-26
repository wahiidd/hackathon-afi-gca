"""A-BF02 (et règle 2 de CLAUDE.md) : chaque fait est donné avec sa source et sa date ; un passage non vérifié
porte la mention « à vérifier sur l'original ».

Ce que B01 prouve : les passages de /search arrivent avec leur citation, leur lien, leur date et leur état de
vérification, et se transforment en citations sans rien perdre. La version du texte, exigée par A-BF02,
n'existe pas encore dans la plateforme (Q15) : elle sera ajoutée quand le décret consolidé sera collecté.
"""
import httpx

from commun.contrats import MENTION_A_VERIFIER, Citation, Passage
from commun.plateforme import ClientPlateforme

URL = "http://127.0.0.1:8800"


def test_les_passages_arrivent_avec_citation_lien_date_et_verification(plateforme_enregistree):
    client = ClientPlateforme("afif", url=URL, transport=plateforme_enregistree.transport())
    passages = client.chercher("délai avis commission de contrôle", limit=3)

    assert passages and all(isinstance(p, Passage) for p in passages)
    for p in passages:
        assert p.citation and p.as_of is not None and p.verified is not None
    requete = [r for r in plateforme_enregistree.requetes if r.url.path == "/search"][0]
    assert requete.url.params["agent"] == "afif"          # l'agent du client, toujours


def test_un_passage_non_verifie_porte_la_mention(plateforme_enregistree):
    client = ClientPlateforme("afifa", url=URL, transport=plateforme_enregistree.transport())
    passage = client.chercher("attestation hypothèque prêt banque", limit=3)[0]
    citation = Citation.depuis_passage(passage)

    assert passage.verified is False and passage.a_verifier
    assert citation.mention() == MENTION_A_VERIFIER == "à vérifier sur l'original"
    assert citation.citation == passage.citation
    assert citation.url == passage.url and citation.date == passage.as_of


def test_le_passage_indique_l_outil_qui_donne_les_chiffres(plateforme_enregistree):
    """AGENTS.md §5 : si `tool` est renseigné, les chiffres viennent de cet outil, jamais du passage."""
    client = ClientPlateforme("afif", url=URL, transport=plateforme_enregistree.transport())
    regles = [p for p in client.chercher("délai avis commission de contrôle", limit=3) if p.doc_kind == "legal_rule"]
    assert regles and all(p.tool == "tender_deadlines" for p in regles)


def test_citation_d_un_resultat_d_outil(plateforme_enregistree):
    client = ClientPlateforme("afifa", url=URL, transport=plateforme_enregistree.transport())
    enveloppe = client.outil("zone_details", code_zone="931208")
    citation = Citation.depuis_source_outil(enveloppe.sources[0], enveloppe.tool)
    assert citation.citation.startswith("afi_dump")
    assert citation.date == enveloppe.sources[0].data_as_of


def test_les_filtres_de_recherche_sont_transmis():
    vues = []

    def capture(requete):
        vues.append(dict(requete.url.params))
        if requete.url.path == "/tools":
            return httpx.Response(200, json={"afifa": [], "afif": []})
        return httpx.Response(200, json=[])
    client = ClientPlateforme("afifa", url=URL, transport=httpx.MockTransport(capture))
    assert client.chercher("huilerie", code_zone="931208", kinds=["legal_article", "legal_rule"], limit=5) == []
    assert vues[-1] == {"q": "huilerie", "agent": "afifa", "code_zone": "931208",
                        "kinds": "legal_article,legal_rule", "limit": "5"}
