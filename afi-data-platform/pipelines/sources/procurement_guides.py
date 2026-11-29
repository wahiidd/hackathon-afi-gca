"""Public procurement guides (HAICOP, ONMP, OECD) -> legal.texts + legal.articles, one article per PDF page.

A-BF02 / A-BF03 (legal answers cite their source) and A-ANX1 (doctrine from the ONMP/HAICOP portal):
the guides explain decree 2014-1039 in plain words. They are doctrine (rank 2) or an external reference
(rank 5), never a legal basis: the JORT text (rank 1) wins, and `chunks` cites them with their page.

Per page:
  1. text layer: `pdftotext` (poppler) when installed, it keeps Arabic ligatures right; else PyMuPDF;
  2. readability score (share of real words); a page under MIN_SCORE, or with almost no text, is OCR'd
     with Tesseract (ara+fra for Arabic guides, fra for French ones). seed/procurement_guides.yaml can force
     `extract: ocr` (broken text layer) or `extract: text`;
  3. cleaning: NFKC (Arabic presentation forms), bidi marks, shadda spacing, running headers and page numbers.

The result is cached in resources/_ocr_raw/guides/<id>.txt (with the PDF's SHA-256), like the zone specs, so
`run procurement_guides` works without Tesseract once the cache is committed. Build the cache on a machine
that has Tesseract (or in the scheduler container):

    python -m pipelines.sources.procurement_guides            # all guides, cache only (no database)
    python -m pipelines.sources.procurement_guides --only ocde-acces-pme-2019 --force
    python -m pipelines.sources.procurement_guides --no-ocr   # text layer only; OCR pages marked "skipped"

then `python -m pipelines.cli run procurement_guides` and `python -m pipelines.cli run chunks`.
Everything is verified = false: a person checks a page against the PDF before it is quoted as such.
"""
import argparse
import collections
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

import yaml

from ..core.db import AFI_SOURCE_DIR, RESOURCES_DIR, ROOT, setting, upsert
from ..core.source import Source
from ..core.text import detect_lang

SEED = ROOT / "seed" / "procurement_guides.yaml"
CACHE_DIR = RESOURCES_DIR / "_ocr_raw" / "guides"
MIN_SCORE = 0.75          # share of real words below which a text-layer page is OCR'd
MIN_CHARS = 80            # a page with less text than this is a scan or a picture: OCR it
OCR_SIDE_PX = 2400        # longest side of the rendered page (≈ 290 dpi on A4), as in inbox_scan
CACHE_FORMAT = 1

def _find_pdftotext():
    """PDFTOTEXT in .env, the PATH, or the copy that ships with Git for Windows / a poppler install."""
    found = setting("PDFTOTEXT") or shutil.which("pdftotext")
    if found:
        return found
    for p in (r"C:\Program Files\Git\mingw64\bin\pdftotext.exe", r"C:\Program Files\poppler\Library\bin\pdftotext.exe",
              "/opt/homebrew/bin/pdftotext", "/usr/local/bin/pdftotext"):
        if os.path.isfile(p):
            return p
    return None


PDFTOTEXT = _find_pdftotext()
# PyMuPDF (fallback) writes the Arabic lam-alef ligature reversed ("اإلطار" for "الإطار"): Arabic guides need pdftotext
NEEDS_PDFTOTEXT = "Arabic text layer needs pdftotext (poppler): install it or set PDFTOTEXT in .env"

_BIDI = re.compile(r"[‎‏‪-‮⁦-⁩﻿]")
_AR_WORD = re.compile(r"^[ء-غف-يً-ْٰٱ-ۓـ]+$")
_LAT_WORD = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿŒœ'’\-]+$")
_LAT_VOWEL = re.compile(r"[aeiouyàâäéèêëîïôöùûüÿœ]", re.I)
_NUMBER = re.compile(r"^[\d٠-٩]+(?:[.,/:\-][\d٠-٩]+)*%?$")
_PUNCT = "«»\"“”'’.,;:!?؟،؛()[]{}•–—-_/|*…"
_PAGE_NO = re.compile(r"^(?:page\s*)?\d{1,3}(?:\s*(?:/|sur|من)\s*\d{1,3})?(?:\s*page\s*\d{1,3}\s*sur)?$|^[ivxlc]{1,6}$"
                      r"|^page\s*\d{1,3}\s*sur$|^sur$|[│|]\s*\d{1,3}$|^\d{1,3}\s*[│|]", re.I)   # "7/69", "1. INTRODUCTION │ 7"
_SCRIPT_EDGE = re.compile(r"(?<=[0-9A-Za-zÀ-ÿ])(?=[ء-ي])|(?<=[ء-يً-ْ])(?=[0-9A-Za-z])")
_HEAD_LAT = re.compile(r"^(?:\d{1,2}(?:\.\d{1,2}){0,3}\.?(?=\s)|[IVX]{1,5}[.\-)]|Chapitre|Partie|Annexe|Introduction|Conclusion"
                       r"|Avant-propos|Résumé|Remerciements|Table des matières)\s*\S.{1,120}$")
_HEAD_AR = re.compile(r"^(?:[.\-–]?\s*[\d٠-٩]{1,2}(?:\.[\d٠-٩]{1,2}){0,3}\s*[-.)]?\s*|[-–]?\s*[IVX]{1,5}\s*[-.]?\s*)?"
                      r"(?:المحور|الباب|الجزء|الفصل|القسم|العنوان|الملحق|مقدمة|مقدّمة|توطئة|تمهيد|الخاتمة|الفهرس|خاتمة)")
# numbered Arabic heading; RTL extraction may put the dot or dash first: ".1 تعريف", "-4 الهيكل", "-I الإطار"
_HEAD_AR_NUM = re.compile(r"^(?:[-–]?\s*[\d٠-٩]{1,2}(?:\.[\d٠-٩]{1,2}){0,3}\s*[-.)]|[.\-–]\s*[\d٠-٩]{1,2}"
                          r"(?:\.[\d٠-٩]{1,2}){0,3}|[-–]\s*[IVX]{1,5})\s*[ء-ي].{1,110}$")


# --- cleaning and scoring (pure functions, unit-tested) ---------------------------------------------------
def clean_page(text):
    """Normalise one page of text; keeps line breaks (paragraphs), never changes the words."""
    t = unicodedata.normalize("NFKC", text or "")
    t = _BIDI.sub("", t).replace("\r", "")
    t = re.sub(r"\(cid:\d+\)", " ", t)
    t = re.sub(r"\s+([ً-ْٰ])", r"\1", t)        # "العموم ّية" -> "العمومّية"
    t = _SCRIPT_EDGE.sub(" ", t)                                 # RTL extraction glues "1039المؤرخ", "-Iالإطار"
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in t.split("\n")]
    out, blank = [], False
    for ln in lines:
        if ln:
            out.append(ln)
            blank = False
        elif not blank and out:
            out.append("")
            blank = True
    return "\n".join(out).strip()


def readability(text):
    """(score, words): share of tokens that are real French/Arabic words or numbers. Re-encoded fonts give
    tokens like `1$)!4')8&$)` and score near 0; a clean page scores above 0.85."""
    tokens = [w.strip(_PUNCT) for w in _SCRIPT_EDGE.sub(" ", text or "").split()]
    tokens = [w for w in tokens if len(w) >= 2]
    if not tokens:
        return 0.0, 0
    good = sum(1 for w in tokens
               if _AR_WORD.match(w) or _NUMBER.match(w) or (_LAT_WORD.match(w) and _LAT_VOWEL.search(w)))
    return round(good / len(tokens), 3), len(tokens)


def needs_ocr(text, policy):
    if policy == "ocr":
        return True
    if policy == "text":
        return False
    score, _ = readability(text)
    return len(text) < MIN_CHARS or score < MIN_SCORE


_EDGE_NO = re.compile(r"^\s*\d{1,3}\s*(?:[│|]|/\s*\d{1,3})\s*|\s*(?:[│|]\s*\d{1,3}|\d{1,3}\s*/\s*\d{1,3}|\d{1,3})\s*$")


def _line_key(line):
    """Same key for a running header whatever its page number ("1. INTRODUCTION │ 9" / "│ 11"), but body lines
    that differ by a number inside them stay distinct."""
    return _EDGE_NO.sub("", line).strip().lower()


def running_lines(pages, min_share=0.25):
    """Lines repeated on many pages (running header/footer, copyright): removed from the article bodies."""
    if len(pages) < 4:
        return set()
    counts = collections.Counter()
    for p in pages:
        counts.update({_line_key(ln) for ln in p.split("\n") if ln and len(ln) <= 120})
    floor = max(3, int(min_share * len(pages)))
    return {k for k, n in counts.items() if n >= floor}


def page_body(text, repeated):
    lines = [ln for ln in text.split("\n")
             if not (ln and (_line_key(ln) in repeated or _PAGE_NO.search(ln.strip())))]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def heading(body):
    """Section heading that opens the page, if any (used as the article title)."""
    for ln in [ln for ln in body.split("\n") if ln][:8]:
        s = ln.strip(" .:")
        if (len(s) < 3 or len(s) > 130 or re.search(r"\.{4,}", s)      # table-of-contents line
                or not (s[0].isalnum() or s[0] in "-–")):               # ")(TUNEPS", a figure label
            continue
        if _HEAD_AR.match(s) or _HEAD_AR_NUM.match(s) or _HEAD_LAT.match(s):
            return s
        if s.isupper() and len(s) >= 6 and re.search(r"[A-Z]{3}", s):
            return s
    return None


def main_lang(body, default):
    lang = detect_lang(body) or default
    return "ar" if lang.startswith("ar") else lang.split("+")[0]


# --- extraction --------------------------------------------------------------------------------------------
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def text_layer(pdf, n_pages):
    """One string per page from the PDF's own text."""
    if PDFTOTEXT:
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp) / "in.pdf"            # ASCII copy: poppler on Windows trips on accents and quotes
            shutil.copyfile(pdf, src)
            r = subprocess.run([PDFTOTEXT, "-q", "-enc", "UTF-8", str(src), "-"], capture_output=True)
            pages = r.stdout.decode("utf-8", "replace").split("\f")
        if r.returncode == 0 and len(pages) >= n_pages:
            return pages[:n_pages]
        print(f"  pdftotext failed on {pathlib.Path(pdf).name} (code {r.returncode}): PyMuPDF used instead")
    import pymupdf
    return [pg.get_text() for pg in pymupdf.open(pdf)]


def tesseract_available():
    from .inbox_scan import TESS
    return bool(shutil.which(TESS) or os.path.isfile(TESS))


def ocr_page(pdf_doc, index, lang):
    """Tesseract on one rendered page; raises FileNotFoundError when Tesseract is not installed."""
    import pymupdf
    from .inbox_scan import TESS, tesseract_env
    if not tesseract_available():
        raise FileNotFoundError(
            f"Tesseract not found ({TESS}). Install it with the Arabic and French languages "
            "(Windows: UB Mannheim installer, then ara.traineddata and fra.traineddata; Mac: brew install tesseract "
            "tesseract-lang; Debian: apt install tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra), or set TESSERACT "
            "in .env, or run in the scheduler container. --no-ocr builds a partial cache without it.")
    pg = pdf_doc[index]
    z = OCR_SIDE_PX / max(pg.rect.width, pg.rect.height)
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "page.png")
        pg.get_pixmap(matrix=pymupdf.Matrix(z, z), colorspace=pymupdf.csGRAY).save(png)
        r = subprocess.run([TESS, png, "stdout", "-l", lang, "--psm", "3"], capture_output=True, env=tesseract_env())
    if r.returncode != 0:
        raise RuntimeError(f"tesseract failed on page {index + 1}: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout.decode("utf-8", "replace")


def extract(pdf, guide, allow_ocr=True, log=print):
    """[(page_no, method, score, text)] for every page; method = text | ocr | skipped."""
    import pymupdf
    doc = pymupdf.open(pdf)
    if guide["lang"] == "ar" and guide.get("extract", "auto") != "ocr" and not PDFTOTEXT:
        raise FileNotFoundError(NEEDS_PDFTOTEXT)
    raw = text_layer(pdf, len(doc))
    lang = "ara+fra" if guide["lang"] == "ar" else "fra"
    out = []
    for i, t in enumerate(raw):
        t = clean_page(t)
        if needs_ocr(t, guide.get("extract", "auto")):
            if allow_ocr:
                t = clean_page(ocr_page(doc, i, lang))
                method = "ocr"
            else:
                method, t = "skipped", ""      # unreadable text is not kept: the page waits for OCR
        else:
            method = "text"
        out.append((i + 1, method, readability(t)[0], t))
        if (i + 1) % 10 == 0:
            log(f"  {guide['id']}: page {i + 1}/{len(doc)}")
    return out


# --- cache -------------------------------------------------------------------------------------------------
def cache_path(guide_id):
    return CACHE_DIR / f"{guide_id}.txt"


def write_cache(guide, pdf_hash, pages):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    head = [f"# guide: {guide['id']}", f"# file: {guide['file']}", f"# pdf_sha256: {pdf_hash}",
            f"# extract: {guide.get('extract', 'auto')}", f"# format: {CACHE_FORMAT}", f"# pages: {len(pages)}"]
    body = [f"\n=== PAGE {n} | {m} | {s:.3f} ===\n{t}" for n, m, s, t in pages]
    cache_path(guide["id"]).write_text("\n".join(head) + "\n" + "".join(body) + "\n", encoding="utf-8")


def read_cache(guide_id):
    """(meta, pages) or (None, None)."""
    p = cache_path(guide_id)
    if not p.exists():
        return None, None
    text = p.read_text(encoding="utf-8")
    meta = dict(re.findall(r"^# (\w+): (.*)$", text, re.M))
    pages = []
    for m in re.finditer(r"^=== PAGE (\d+) \| (\w+) \| ([\d.]+) ===\n(.*?)(?=^=== PAGE |\Z)", text, re.M | re.S):
        pages.append((int(m.group(1)), m.group(2), float(m.group(3)), m.group(4).strip()))
    return meta, pages


def load_seed():
    return yaml.safe_load(SEED.read_text(encoding="utf-8"))["guides"]


def guides_dir(location="data"):
    d = setting("PROCUREMENT_GUIDES_DIR")
    if d:
        p = pathlib.Path(d)
        return p if p.is_absolute() else (ROOT / p).resolve()
    return AFI_SOURCE_DIR / location


def build(guide, folder, force=False, allow_ocr=True, log=print):
    """Pages of one guide, from the cache when it matches the PDF, else extracted (and cached)."""
    pdf = folder / guide["file"]
    meta, pages = read_cache(guide["id"])
    if not pdf.exists():
        if pages:
            return pages, f"{guide['file']} not found: loaded from the cache"
        raise FileNotFoundError(f"{pdf} not found and no cache {cache_path(guide['id'])}; "
                                "set AFI_SOURCE_DIR or PROCUREMENT_GUIDES_DIR")
    h = sha256(pdf)
    fresh = (meta and meta.get("pdf_sha256") == h and meta.get("extract") == guide.get("extract", "auto")
             and meta.get("format") == str(CACHE_FORMAT))
    skipped = sum(1 for _, m, _, _ in pages or [] if m == "skipped")
    if fresh and not force:
        if not skipped or not allow_ocr:
            return pages, None
        if not tesseract_available():          # partial cache, no OCR engine here: load what reads, say what waits
            return pages, f"{guide['id']}: {skipped} pages wait for OCR (Tesseract not installed here)"
    log(f"{guide['id']}: extracting {guide['file']}")
    pages = extract(pdf, guide, allow_ocr=allow_ocr, log=log)
    write_cache(guide, h, pages)
    return pages, None


def articles(pages, default_lang):
    """One article per page with text: number 'p. N', title = heading of the page, body without running lines."""
    usable = [(n, m, s, t) for n, m, s, t in pages if m != "skipped"]
    repeated = running_lines([t for _, _, _, t in usable])
    out = []
    for n, m, s, t in usable:
        body = page_body(t, repeated)
        if len(body) < 40:                        # blank page, cover image
            continue
        out.append({"number": f"p. {n}", "page": n, "title": heading(body), "body": body, "method": m, "score": s,
                    "lang": main_lang(body, default_lang)})
    return out


# --- source ------------------------------------------------------------------------------------------------
class Src(Source):
    category = "legal"

    def fetch(self):
        folder = guides_dir(self.conf.get("location", "data"))
        docs = []
        for g in load_seed():
            pages, note = build(g, folder, allow_ocr=True)
            if note:
                self.notes.append(note)
            docs.append({"guide": g, "pages": pages, "pdf": folder / g["file"]})
        return docs

    def load(self, cur, docs):
        from .legal_seed import upsert_article
        sid, seen, changed = self.id, 0, 0
        for d in docs:
            g = d["guide"]
            changed += upsert(cur, "legal.texts", "id", dict(
                id=g["id"], title=g["title"], kind=g["kind"], rank=g["rank"], lang=g["lang"], scope="procurement",
                location=_rel(d["pdf"]), url=g.get("url"),
                legal_version=f"{g['issuer']}, édition {g['edition']}",
                version_source="page de garde du PDF (pas un texte du JORT : ne fait pas foi)"), sid)
            ids = []
            for a in articles(d["pages"], g["lang"]):
                tags = ["guide", g["kind"], "ocr" if a["method"] == "ocr" else "text_layer"]
                aid, ch = upsert_article(cur, sid, g["id"], a["number"], a["title"], a["body"], a["lang"],
                                         verified=False, tags=tags)
                cur.execute("UPDATE legal.articles SET page = %s WHERE id = %s AND page IS DISTINCT FROM %s",
                            (a["page"], aid, a["page"]))
                ids.append(aid)
                seen += 1
                changed += ch
            cur.execute("UPDATE legal.articles SET valid_to = current_date WHERE text_id=%s AND valid_to IS NULL "
                        "AND NOT (id = ANY(%s))", (g["id"], ids))
        self.notes.append("run `chunks` next so /search finds the guides")
        return seen, changed


def _rel(path):
    try:
        return str(pathlib.Path(path).resolve().relative_to(AFI_SOURCE_DIR.resolve())).replace("\\", "/")
    except ValueError:
        return pathlib.Path(path).name


# --- command line: build or refresh the cache without a database -------------------------------------------
def cli(argv=None):
    ap = argparse.ArgumentParser(description="Extract the procurement guides (text layer + Tesseract) into the cache.")
    ap.add_argument("--dir", help="folder holding the PDFs (default: AFI_SOURCE_DIR/data or PROCUREMENT_GUIDES_DIR)")
    ap.add_argument("--only", action="append", help="guide id from seed/procurement_guides.yaml (repeatable)")
    ap.add_argument("--force", action="store_true", help="re-extract even when the cache matches the PDF")
    ap.add_argument("--no-ocr", action="store_true", help="text layer only; pages that need OCR are marked skipped")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    folder = pathlib.Path(a.dir) if a.dir else guides_dir()
    print(f"text layer: {PDFTOTEXT or 'PyMuPDF (pdftotext not found)'}")
    status = 0
    for g in load_seed():
        if a.only and g["id"] not in a.only:
            continue
        try:
            pages, note = build(g, folder, force=a.force, allow_ocr=not a.no_ocr)
        except (FileNotFoundError, RuntimeError) as e:
            print(f"{g['id']}: ERROR {e}")
            status = 1
            continue
        kinds = collections.Counter(m for _, m, _, _ in pages)
        arts = articles(pages, g["lang"])
        avg = sum(s for _, m, s, _ in pages if m != "skipped") / max(1, len(pages) - kinds["skipped"])
        print(f"{g['id']}: {len(pages)} pages ({', '.join(f'{k} {v}' for k, v in kinds.items())}), "
              f"{len(arts)} articles, mean readability {avg:.2f}" + (f" — {note}" if note else ""))
    return status


if __name__ == "__main__":
    sys.exit(cli())
