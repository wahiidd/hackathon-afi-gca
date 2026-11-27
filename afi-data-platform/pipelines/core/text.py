"""Text helpers shared by sources: normalisation for matching (not for storage: data is stored as is)."""
import re
import unicodedata

_AR = str.maketrans({"ڤ": "ق", "أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "ـ": ""})

_AR_RX = re.compile(r"[؀-ۿ]")
_LAT_RX = re.compile(r"[A-Za-zÀ-ÿ]")
_EN_WORDS = {"the", "and", "of", "to", "for", "with", "is", "are", "in", "on", "your", "you", "this", "investment"}
_FR_WORDS = {"le", "la", "les", "des", "et", "du", "de", "pour", "dans", "est", "une", "sur", "aux", "vous"}


def detect_lang(text):
    """Cheap language guess for indexing: 'ar', 'fr', 'en', or 'fr+ar' when both scripts are substantial."""
    t = text or ""
    ar, lat = len(_AR_RX.findall(t)), len(_LAT_RX.findall(t))
    if ar + lat == 0:
        return None
    if ar > 0.6 * (ar + lat):
        return "ar"
    words = re.findall(r"[a-zà-ÿ]+", t.lower())
    en, fr = sum(w in _EN_WORDS for w in words), sum(w in _FR_WORDS for w in words)
    latin = "en" if en > fr else "fr"
    return latin + "+ar" if ar > 0.25 * (ar + lat) else latin


def clean_ocr(text):
    """Index copy only (the stored article stays as is): drop bidi marks and stray Arabic fragments that
    Tesseract reads from stamps and margins in French zone specs."""
    t = re.sub(r"[‎‏‪-‮⁦-⁩]", "", text or "")
    ar, lat = len(_AR_RX.findall(t)), len(_LAT_RX.findall(t))
    if lat and ar < 0.2 * (ar + lat):
        t = re.sub(r"[؀-ۿ][؀-ۿ\s\d.,:;()\-]*", " ", t)
    t = re.sub(r"(?<!\w)[|_~«»]+(?!\w)", " ", t)
    return re.sub(r"[ \t]+", " ", t).strip()


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", str(s)).translate(_AR)
    s = re.sub(r"[ً-ْ]", "", s)                 # Arabic diacritics
    s = re.sub(r"\b0(\d)\b", r"\1", s)                    # 02 -> 2
    s = re.sub(r"(\D)(\d)", r"\1 \2", s)                  # قابس3 -> قابس 3
    s = re.sub(r"\s+", " ", s).strip().lower()
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn" or "؀" <= c <= "ۿ")


def match_zone(text, aliases):
    """aliases: list of (alias_norm, code_zone) in priority order. Returns code_zone or None."""
    t = norm(text)
    for a, code in aliases:
        if a and a in t:
            return None if code == "NONE" else code
    return None


AR_MONTHS = {"جانفي": 1, "حانفي": 1, "فيفري": 2, "مارس": 3, "أفريل": 4, "افريل": 4, "ماي": 5, "جوان": 6,
             "جويلية": 7, "أوت": 8, "اوت": 8, "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12}


def parse_month(text):
    """'فيفري 2026' -> '2026-02-01'; 'جويلية وأوت 2026' -> first month. Returns (iso or None, issue or None)."""
    if not text:
        return None, None
    s = str(text).strip()
    year = re.search(r"(20\d\d)", s)
    month = None
    for name, m in AR_MONTHS.items():
        if name in s:
            pos = s.index(name)
            if month is None or pos < month[1]:
                month = (m, pos)
    if not (year and month):
        return None, f"unparsed date '{s}'"
    issue = "typo 'حانفي' read as جانفي" if "حانفي" in s else ("month range, first month kept" if " و" in s and s.count(" ") > 1 else None)
    return f"{year.group(1)}-{month[0]:02d}-01", issue
