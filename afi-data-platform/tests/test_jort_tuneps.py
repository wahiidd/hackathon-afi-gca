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


def test_jort_issue_without_texts_yet_is_empty():
    # numéro tout juste paru : l'en-tête existe mais pas encore la liste ; fetch() le saute et le relit au passage suivant
    issue = jort.Src._issue(SimpleNamespace(content='JORT n°: 110 du 13/11/2026'.encode('utf-8')))
    assert issue['issue_no'] == 110 and issue['items'] == []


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
