# Resources: what we start with

Prepared on 2026-11-25 for the AFI Agentic Hackathon (28–29 Nov 2026, ESPRIT, Salle A11). **Agent names:** **Afifa** = use case 1, the investor agent (AFI's official documents call it "Dalila"); **Afif** = use case 2, the internal procurement agent. See [NEEDS.md](NEEDS.md) for the triage and [MINDMAP.md](MINDMAP.md) for the map.

## Layout

Each numbered file exists in all three languages: `fr/`, `en/`, `ar/` (Arabic is right-to-left).

| # | Content | Treatment | For |
|---|---|---|---|
| 01 | Afifa specification (BF1–24, BNF1–19, stack, endpoint, tags) | full translation | Afifa |
| 05 | Procurement functional needs (one agent, 4 modules) | full translation | Afif |
| 06 | Detailed procurement AI spec (decree articles, deadlines, organs, acceptance tests) | full translation | Afif |
| 07 | Annual procurement plan 2026: columns, vocabulary, import model | dictionary | Afif |
| 08 | Tender tracker: columns, **deadline formulas**, Arabic status strings | dictionary | Afif |
| 09 | Late-penalty rule + formula | full translation | Afif |
| 10 | `afi.sql`: tables, columns, codes, KB topics, test questions, privacy | dictionary | Afifa |
| 11 | DALILA deck: pillars, personas, expected answer, scope | extraction | Afifa |
| 12 | 23 zone specifications: comparison table + common clauses | extraction | Afifa |
| 13 | Brand colours and fonts, AFI key figures, official URLs | reference | both |

Also in this folder:

- `fr/zones/` holds the French source excerpts for each zone: the key articles as raw OCR text, ready for indexing (RAG).
- `_ocr_raw/` holds the full OCR text of the 23 zone PDFs.

## What we start with

**Afifa (investor agent)** has:
- real zones and plots in `afi.sql`;
- 85 validated Q&A, 150 official pages and 214 real questions;
- rules for 23 zones;
- 3 personas and an expected dialogue.

What is missing:
- code labels (lot stage, state and nature; zone type and level);
- 38 zone specs;
- auction data and regional indicators.

**Afif (procurement agent)** has:
- the legal rule set from Decree 2014-1039;
- AFI's real deadline formulas;
- the 2026 plan to import;
- the penalty formula.

What is missing:
- DG internal notes;
- the art. 51 procedure manual;
- CCAG versions;
- whether the 15-day evaluation deadline counts calendar or working days.

## Things to keep in mind

- **Tanneries and oil mills are banned in 15 of the 23 zone specs.** The deck's olive-oil example has to go through this check.
- **Privacy:** never expose `LOT_PROMOTEUR` or contract data, and never send them to an external model. For neighbouring plots, give the sector only.
- **OCR values must be checked** on the PDF before they are quoted as final.
