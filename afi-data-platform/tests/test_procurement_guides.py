"""procurement_guides: page scoring, cleaning, headings, cache round trip, seed. No database, no Tesseract."""
import pytest

from pipelines.sources import procurement_guides as pg

CIPHER = ("#$)!4')8&$)!$+%1/?$+*!1L$+)$7?1$!($)!P,.*$&4)!'+*$4+$)!$*c/&!$T*$4+$)!G!1L$+*'*6!5&?1'8&$! "
          "(L/4(4$! 6./+/7'8&$D! 5/1'*'8&$D! )/.',1! $*! $+-'4/++$7$+*,1! )&).$5*'?1$)! (L,PP$.*$4!")
FRENCH = ("Les risques englobent l'ensemble des facteurs internes et/ou externes à l'entité publique d'ordre "
          "économique, politique, social et environnemental susceptibles d'affecter temporairement les objectifs.")
ARABIC = ("تعتبر منظومة الشراء العمومي على الخط منظومة وطنية تمكن من التصرف في مختلف عمليات الشراء العمومي "
          "على الخط باستعمال أحدث تكنولوجيات الاتصال التي تؤمن سلامة عملية إبرام الصفقات والشراءات العمومية")


def test_readability_separates_real_text_from_re_encoded_fonts():
    assert pg.readability(FRENCH)[0] > 0.9
    assert pg.readability(ARABIC)[0] > 0.9
    assert pg.readability(CIPHER)[0] < 0.3
    assert pg.readability("(cid:12)(cid:3)(cid:29) (cid:7)")[0] < 0.3
    assert pg.readability("") == (0.0, 0)


def test_needs_ocr_follows_policy_and_score():
    assert pg.needs_ocr(CIPHER, "auto")
    assert not pg.needs_ocr(FRENCH, "auto")
    assert pg.needs_ocr("12", "auto")                     # almost no text: scan or picture
    assert pg.needs_ocr(FRENCH, "ocr")
    assert not pg.needs_ocr(CIPHER, "text")


def test_clean_page_normalises_arabic_and_keeps_words():
    raw = "‫ﻣﻦ ‬الصفقات العموم ّية\n\n\n\nسطر  ثان"
    out = pg.clean_page(raw)
    assert out.startswith("من الصفقات العمومّية")         # presentation forms -> letters, bidi marks gone, shadda joined
    assert out.endswith("سطر ثان")
    assert "\n\n\n" not in out


def test_running_lines_and_page_numbers_are_removed():
    pages = [f"الدليل العام للصفقات العموميّة\n{n}/69\nنص الصفحة رقم {n} عن الصفقات العمومية" for n in range(1, 9)]
    rep = pg.running_lines(pages)
    body = pg.page_body(pages[2], rep)
    assert "الدليل العام" not in body and "/69" not in body
    assert body.startswith("نص الصفحة")


def test_rtl_glue_is_split_and_oecd_running_header_dropped():
    assert pg.clean_page("الأمر عدد 1039المؤرخ في") == "الأمر عدد 1039 المؤرخ في"
    assert pg.readability("-IIIالشروط الفنية لاستعمال منظومة الشراء العمومي على الخط")[0] > 0.8
    body = pg.page_body("1. INTRODUCTION │ 7\n1. Introduction\nLes marchés publics désignent la pratique", set())
    assert body.startswith("1. Introduction")
    assert pg.page_body("texte de la page\n6/69\nPage 6 sur", set()) == "texte de la page"


@pytest.mark.parametrize("body,expected", [
    ("I- الإطار العام للصفقات العموميّة\nنص", "I- الإطار العام للصفقات العموميّة"),
    (".1 تعريف الصفقات العمومّية\nنص", "1 تعريف الصفقات العمومّية"),
    ("-4 الهيكل المتصرف في المنظومة\nنص", "-4 الهيكل المتصرف في المنظومة"),
    ("المحور الأول : التعريف\nنص", "المحور الأول : التعريف"),
    ("2.3 Stratégie d'allotissement\ntexte", "2.3 Stratégie d'allotissement"),
    ("5.1 Qu'est-ce qu'un risque ? ....................... 12\nnormal text here", None),   # table of contents
    ("simple phrase sans titre qui continue le paragraphe précédent", None),
    ("200.000 د 100.000 د 100.000 د 50.000 د\nالأشغال", None),                    # amounts of a table, not a title
    (")(TUNEPS\nنص", None),
])
def test_heading(body, expected):
    assert pg.heading(body) == expected


def test_articles_one_per_page_and_skip_blank_or_skipped():
    pages = [(1, "text", 0.9, "HAICOP"), (2, "text", 0.95, ARABIC), (3, "skipped", 0.0, ""), (4, "ocr", 0.88, FRENCH)]
    arts = pg.articles(pages, "ar")
    assert [a["number"] for a in arts] == ["p. 2", "p. 4"]
    assert [a["lang"] for a in arts] == ["ar", "fr"]
    assert arts[1]["method"] == "ocr"


def test_cache_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(pg, "CACHE_DIR", tmp_path)
    g = {"id": "demo", "file": "demo.pdf", "extract": "auto"}
    pages = [(1, "text", 0.912, ARABIC), (2, "ocr", 0.801, FRENCH + "\n\n=== not a page marker")]
    pg.write_cache(g, "abc", pages)
    meta, back = pg.read_cache("demo")
    assert meta["pdf_sha256"] == "abc" and meta["extract"] == "auto" and meta["pages"] == "2"
    assert [(n, m) for n, m, _, _ in back] == [(1, "text"), (2, "ocr")]
    assert back[1][3].startswith("Les risques")


def test_seed_is_consistent():
    guides = pg.load_seed()
    assert len(guides) == 6 and len({g["id"] for g in guides}) == 6
    for g in guides:
        assert g["file"].lower().endswith(".pdf")
        assert g["lang"] in ("ar", "fr") and g["extract"] in ("auto", "ocr", "text")
        # doctrine of the Tunisian procurement authority = rank 2; a foreign study never outranks it
        assert (g["kind"], g["rank"]) in (("doctrine", 2), ("reference", 5))
        assert ("OCDE" in g["issuer"]) == (g["kind"] == "reference")
