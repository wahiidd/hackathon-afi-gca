"""PR-P2: /search favours AFI's own Q&A (kb_qa) for service questions. PR-P3: the onmp_watch tool (A-ANX1)."""
import datetime as dt
from contextlib import contextmanager

import pytest

from pipelines.core import tools as T
from pipelines.core.db import connect
from pipelines.core.search import is_service_question, search


# --- PR-P2: service questions -> kb_qa first (D-BF22, D-BF23) --------------------------------------------
@pytest.mark.parametrize("q,kb_id", [
    ("La banque me demande un papier pour mon prêt", "19"),          # D-BF22 example: mortgage certificate
    ("comment obtenir une attestation de mainlevée", "23"),
    ("كيف أتحصل على شهادة رفع اليد", "23"),                            # Arabic question, French Q&A
    ("how do I get a copy of my sale contract", "22"),
    ("vente aux enchères lots AFI", "24"),
    ("comment contacter AFI", "26"),
    ("attestation de situation foncière prix", "18"),
])
def test_service_question_puts_kb_qa_first(q, kb_id):
    r = search(q, agent="afifa", limit=5)
    assert r[0]["doc_kind"] == "kb_qa", (q, [(x["doc_kind"], x["doc_ref"]) for x in r])
    assert kb_id in [x["doc_ref"] for x in r[:3] if x["doc_kind"] == "kb_qa"], q
    assert r[0]["citation"] and r[0]["as_of"]


def test_service_detection():
    assert is_service_question({("service", "auction"): []})
    assert is_service_question({("topic", "documents"): []})
    assert not is_service_question({("activity", "oil_mill"): [], ("place", "Le Kef"): []})
    assert not is_service_question({("topic", "threshold"): []})


@pytest.mark.parametrize("q,kind", [
    ("huilerie Kef", "legal_"),                  # not a service question: the ban rule stays first
    ("seuil appel d'offres", "legal_rule"),
])
def test_non_service_questions_unchanged(q, kind):
    assert search(q)[0]["doc_kind"].startswith(kind)


def test_afif_search_never_gets_kb_qa():
    r = search("comment obtenir une attestation de mainlevée", agent="afif", limit=8)
    assert all(x["doc_kind"] != "kb_qa" for x in r)


# --- PR-P3: onmp_watch ------------------------------------------------------------------------------------
@pytest.fixture
def same_tx(monkeypatch):
    """Run the tool inside the test's transaction, so test rows are rolled back afterwards."""
    with connect() as conn, conn.cursor() as cur:
        class Existing:
            def __enter__(self): return self
            def __exit__(self, *a): return False

            @contextmanager
            def cursor(self): yield cur
        monkeypatch.setattr(T, "connect", lambda: Existing())
        yield cur
        conn.rollback()


def test_onmp_watch_registered_for_afif():
    assert "onmp_watch" in T.TOOLS and "onmp_watch" in T.AGENT_TOOLS["afif"]


def test_onmp_watch_empty_result_is_explicit(same_tx):
    cur = same_tx
    cur.execute("SELECT count(*) n FROM knowledge.official_pages WHERE site = 'onmp'")
    if not cur.fetchone()["n"]:
        pytest.skip("onmp_watch never loaded")
    r = T.onmp_watch(since=(dt.date.today() + dt.timedelta(days=1)).isoformat())
    assert r["tool"] == "onmp_watch" and r["sources"][0]["source_id"] == "onmp_watch"
    assert r["data"]["result"] == "no new publication detected" and r["data"]["items"] == []
    assert any("no new publication detected" in n for n in r["notes"])


def test_onmp_watch_reports_new_and_changed_items_without_private_fields(same_tx):
    cur = same_tx
    cur.execute("SELECT count(*) n FROM knowledge.official_pages WHERE site = 'onmp'")
    if not cur.fetchone()["n"]:
        pytest.skip("onmp_watch never loaded")
    tender = ("Créez votre compte\nAcheteur public\nVous voulez insérer?\nS'inscrire\nFournisseur\nS'inscrire\n"
              "Détail de l'appel d'offres\nObjet\nTravaux de test de la veille\nDate de publication\n28-11-2026\n"
              "Etat\nPublié\nNuméro A.O :\nTender-TEST-1\nAcheteur public :\nAgence de test\n")
    award = ("Créez votre compte\nAcheteur public\nS'inscrire\nFournisseur\nS'inscrire\nId\nTender-TEST-2\n"
             "Date de publication\n28.11.2026\nObjet\nFournitures de test\nAcheteur public\nOffice de test\n"
             "Catégorie de résultat\nAttribué\nRaison sociale fr\nSOCIETE SECRETE TEST\nRNE\n9999999X\n")
    cur.execute("""INSERT INTO knowledge.official_pages (site, url, title, content, first_seen, changed_at, captured_at,
                                                         fetched_at, source_id)
                   VALUES ('onmp', 'https://www.marchespublics.gov.tn/fr/appels-doffres/Tender-TEST-1', 'HAICOP', %s,
                           now() + interval '1 day', now() + interval '1 day', now(), now(), 'onmp_watch'),
                          ('onmp', 'https://www.marchespublics.gov.tn/fr/resultats/Award-TEST-2', 'HAICOP', %s,
                           now() + interval '1 day', now() + interval '1 day', now(), now(), 'onmp_watch'),
                          ('onmp', 'https://www.marchespublics.gov.tn/fr/annonces', 'HAICOP', 'listing page',
                           now() + interval '1 day', now() + interval '1 day', now(), now(), 'onmp_watch')
                   ON CONFLICT (url) DO UPDATE SET first_seen = EXCLUDED.first_seen""", (tender, award))
    # an existing baseline page whose text changed later is reported as 'changed'
    cur.execute("""UPDATE knowledge.official_pages SET changed_at = first_seen + interval '2 days'
                   WHERE site = 'onmp' AND url LIKE '%%/legislation' RETURNING url""")
    changed = cur.fetchone()
    r = T.onmp_watch(since=(dt.date.today() + dt.timedelta(days=1)).isoformat())
    d = r["data"]
    assert d["result"] == "new_items"
    by_url = {i["url"]: i for i in d["items"]}
    t = by_url["https://www.marchespublics.gov.tn/fr/appels-doffres/Tender-TEST-1"]
    assert (t["kind"], t["change"], t["title"], t["ref"], t["buyer"], t["portal_status"], t["review_status"]) == \
        ("tender", "new", "Travaux de test de la veille", "Tender-TEST-1", "Agence de test", "Publié", "to_review")
    assert t["published_on"] == dt.date(2026, 11, 28) and t["detected_at"]
    a = by_url["https://www.marchespublics.gov.tn/fr/resultats/Award-TEST-2"]
    assert (a["kind"], a["portal_status"], a["buyer"]) == ("award", "Attribué", "Office de test")
    assert "SECRETE" not in repr(d) and "9999999X" not in repr(d)          # winner and tax id never leave the DB
    assert not any(i["kind"] == "listing" or i["url"].endswith("/annonces") for i in d["items"])
    if changed:
        assert by_url[changed["url"]]["change"] == "changed" and by_url[changed["url"]]["kind"] == "legal_texts"
    only = T.onmp_watch(since=(dt.date.today() + dt.timedelta(days=1)).isoformat(), kind="award")["data"]["items"]
    assert [i["kind"] for i in only] == ["award"]


def test_onmp_watch_errors():
    with pytest.raises(ValueError):
        T.onmp_watch(since="hier")
    with pytest.raises(ValueError):
        T.onmp_watch(kind="gossip")
