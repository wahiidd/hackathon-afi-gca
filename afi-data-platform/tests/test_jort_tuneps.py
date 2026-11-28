"""Regression tests for the two public-source adapters; no live HTTP is required."""
import datetime as dt
from types import SimpleNamespace

import pytest

from pipelines.core import tools
from pipelines.sources import jort, tuneps


def test_jort_topics_normalize_accents():
    assert 'procurement' in jort.topics_of('Décret relatif aux marchés publics')
    assert 'industrial_land' in jort.topics_of('Agence foncière industrielle')
    assert not jort.topics_of('Avis sans rapport')


def test_jort_issue_rows_preserve_duplicate_titles():
    html = '''<p>JORT n°: 110 du 13/11/2026</p>
    <div id="A12_1"><span id="A12_1_A3">Ministère</span><a name="A2">Avis identique</a></div>
    <div id="A12_2"><a name="A2">Avis identique</a></div>'''
    issue = jort.Src._issue(SimpleNamespace(content=html.encode('utf-8')))
    assert issue['issue_no'] == 110
    assert issue['issue_date'] == dt.date(2026, 11, 13)
    assert [x['row_no'] for x in issue['items']] == [1, 2]
    assert issue['items'][1]['ministry'] == 'Ministère'


@pytest.mark.parametrize('button', ['A6', 'A11'])
def test_jort_pdf_button_detected_per_page(button):
    html = f'''<a href="javascript:{{_JSL(_PAGE_,'{button}','_self','','')}}">PDF-texte</a>'''
    assert jort._pdf_button(SimpleNamespace(content=html.encode())) == button


def test_jort_pdf_button_missing_fails_closed():
    with pytest.raises(ValueError, match='button not found'):
        jort._pdf_button(SimpleNamespace(content=b'<a>Not a PDF</a>'))


def test_jort_empty_issue_fails_closed():
    with pytest.raises(ValueError, match='no text rows'):
        jort.Src._issue(SimpleNamespace(content='JORT n°: 110 du 13/11/2026'.encode('utf-8')))


def test_jort_newest_issue_may_be_empty():
    issue = jort.Src._issue(SimpleNamespace(content='JORT n°: 114 du 27/11/2026'.encode('utf-8')), allow_empty=True)
    assert issue['issue_no'] == 114 and issue['items'] == []


class _NoDone:
    """connect() stand-in: no issue read yet."""
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False
    def cursor(self):
        return self
    def execute(self, *a):
        pass
    def fetchall(self):
        return []


def _listing(*issues):
    links = ''.join(f"""<p>JORT n°: {no} du {d}</p><a href="javascript:A7.value={row};javascript:{{_JSL(_PAGE_,'A14')}}">JORT n&deg;: {no} du {d}</a>"""
                    for row, no, d in issues)
    return SimpleNamespace(content=links.encode('latin-1'))


def _issue_page(no, d, titles):
    rows = ''.join(f'<div id="A12_{i}"><a name="A2">{t}</a></div>' for i, t in enumerate(titles, 1))
    return SimpleNamespace(content=f'<p>JORT n°: {no} du {d}</p>{rows}'.encode('utf-8'))


def _fake_fetch(monkeypatch, pages):
    src = jort.Src({})
    src.id, src.notes = 'jort', []
    monkeypatch.setattr(jort, 'connect', lambda: _NoDone())
    monkeypatch.setattr(src, '_open_listing', lambda: _listing((1, 114, '27/11/2026'), (2, 113, '25/11/2026')))
    monkeypatch.setattr(src, '_open_issue', lambda row: pages[row])
    monkeypatch.setattr(jort, '_pdf_button', lambda page: 'A11')
    return src


def test_jort_skips_empty_newest_issue_and_loads_older(monkeypatch):
    """[A-ANX1] today's issue without its list of texts must not block the older issues."""
    src = _fake_fetch(monkeypatch, {1: _issue_page(114, '27/11/2026', []),
                                    2: _issue_page(113, '25/11/2026', ['Avis sans rapport'])})
    out = src.fetch()
    assert [i['issue_no'] for i in out['issues']] == [113]
    assert src.data_as_of == dt.datetime(2026, 11, 25, tzinfo=dt.timezone.utc)
    assert len(src.notes) == 1 and 'JORT n° 114 du 27/11/2026' in src.notes[0] and 'retried' in src.notes[0]


def test_jort_empty_older_issue_still_fails_closed(monkeypatch):
    src = _fake_fetch(monkeypatch, {1: _issue_page(114, '27/11/2026', ['Avis sans rapport']),
                                    2: _issue_page(113, '25/11/2026', [])})
    with pytest.raises(ValueError, match='no text rows'):
        src.fetch()


def test_jort_retries_once_when_iort_returns_no_form(monkeypatch):
    src = jort.Src({})
    calls = []
    def click(resp, button, extra=None):
        calls.append(button)
        if len(calls) == 1:
            raise ValueError("IORT: no form on the page before 'A14' (site changed?)")
        return 'issue page'
    monkeypatch.setattr(src, '_open_listing', lambda: 'listing')
    monkeypatch.setattr(src, '_click', click)
    monkeypatch.setattr(jort.time, 'sleep', lambda s: None)
    assert src._open_issue(1) == 'issue page' and calls == ['A14', 'A14']


def test_tuneps_parse_omits_staff_names():
    row = {'bidNo': '1', 'bidNmFr': 'Avis', 'bidInstNm': 'AFI', 'epBidMasterId': 1,
           'publicDt': '2026-11-02 12:00:00', 'staffName': 'secret'}
    detail = {'procedureTypeStrFr': "Appel d’offres", 'chairName': 'secret'}
    result = tuneps.Src({}).parse(([row], [], {'1': detail}))[0]
    assert result['published_at'].utcoffset() == dt.timedelta(hours=1)
    assert result['procedure_type'] == 'Appel d’offres'
    assert 'secret' not in str(result)


def test_tuneps_page_offset_is_page_number(monkeypatch):
    s = tuneps.Src({})
    calls = []
    def fake(method, path, body=None):
        page = body['pagination']['offSet']
        calls.append(page)
        return {'data': [page], 'total': 2}
    monkeypatch.setattr(s, '_call', fake)
    assert s._list('bid/master/data', 'bidInstNm') == [0, 1]
    assert calls == [0, 1]


def test_tuneps_incomplete_pagination_fails(monkeypatch):
    source = tuneps.Src({})
    monkeypatch.setattr(source, '_call', lambda *a, **kw: {'data': [], 'total': 2})
    with pytest.raises(ValueError, match='pagination incomplete'):
        source._list('bid/master/data', 'bidInstNm')


def test_agent_tools_registered_and_validate():
    assert 'tuneps_notices' in tools.AGENT_TOOLS['afif']
    assert 'tuneps_notices' not in tools.AGENT_TOOLS['afifa']
    assert 'jort_watch' in tools.AGENT_TOOLS['afif'] and 'jort_watch' in tools.AGENT_TOOLS['afifa']
    with pytest.raises(ValueError):
        tools.jort_watch('not-a-topic')
    with pytest.raises(ValueError):
        tools.tuneps_notices('not-a-kind')


def test_source_tools_expose_freshness():
    jort_result = tools.jort_watch(limit=2)
    tuneps_result = tools.tuneps_notices(kind='bid', limit=2)
    assert jort_result['sources'] and len(jort_result['data']) <= 2
    assert tuneps_result['sources'] and len(tuneps_result['data']) <= 2
    assert all(r['kind'] == 'bid' for r in tuneps_result['data'])
