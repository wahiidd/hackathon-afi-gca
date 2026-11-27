"""Remove personal data before text enters knowledge.* or the search index (BNF9, BNF16).

Removes: e-mails, phone numbers (Tunisian 8 digits, +216), CIN (8 digits), RNE / tax ids,
names introduced by "je m'appelle / mon nom est / my name is / ana esmi / اسمي".
Session ids are replaced by a short one-way hash.
"""
import hashlib
import re

_RULES = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?:\+|00)\s?216[\s.-]?\d{2}[\s.-]?\d{3}[\s.-]?\d{3}"), "[phone]"),
    (re.compile(r"\b\d{7}\s?[A-Za-z](?:/[A-Za-z]/[A-Za-z]/\d{3})?\b"), "[rne]"),          # matricule fiscal / RNE
    (re.compile(r"\b[2-9]\d[\s.-]?\d{3}[\s.-]?\d{3}\b"), "[phone]"),                      # 8-digit mobile/landline
    (re.compile(r"\b[01]\d{7}\b"), "[cin]"),                                              # CIN: 8 digits starting 0/1
    (re.compile(r"(?i)(je m'appelle|mon nom est|my name is|i am called|ana esmi|esmi|اسمي|انا اسمي)\s+[^\s,.;!?]+(\s+[^\s,.;!?]+)?"),
     r"\1 [name]"),
    (re.compile(r"(?i)\b(M\.|Mr\.?|Mme\.?|Mlle\.?|Monsieur|Madame|السيد|السيدة)\s+[A-ZÀ-ÖØ-Þ؀-ۿ][^\s,.;!?]*"),
     r"\1 [name]"),
]


def clean(text):
    if not text:
        return text
    out = str(text)
    for rx, rep in _RULES:
        out = rx.sub(rep, out)
    return out


def session_key(session_id):
    if not session_id:
        return None
    return hashlib.sha256(str(session_id).encode()).hexdigest()[:16]


_PII_CHECK = re.compile(r"[\w.+-]+@[\w-]+\.\w+|(?:\+216)|\b[2-9]\d{7}\b|\b[01]\d{7}\b")


def has_pii(text):
    return bool(text and _PII_CHECK.search(str(text)))
