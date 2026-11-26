# Resource needs — what we need from each file, and how we treat it

Date: 2026-11-25. Hackathon: **28 & 29 November 2026, 14:00, ESPRIT**. Our team: Salle A11 (third team listed).

**Rule:** we only translate what the build will read, quote or test against. Everything else is used where it is, or skipped.

## What the build needs (derived from the two official specs)

| # | Need | Used by | Comes from |
|---|---|---|---|
| N1 | Functional + non-functional requirements, acceptance tests (BF/BNF), deliverables | Afifa, Afif | Afifa CC, procurement CC + needs doc |
| N2 | Domain vocabulary in FR/EN/AR (+ Tunisian) for the ontology / synonyms (BF16–17) | Afifa | Afifa CC, deck, DB, zone CCs |
| N3 | Zone & plot data model and codes (status, stage, nature, prices, amenities) | Afifa | `afi.sql` |
| N4 | Per-zone rules: allowed / forbidden activities, building rules, buyer obligations (Pilier 1 "activités autorisées", citing the CC article) | Afifa | 23 scanned zone CCs (OCR) |
| N5 | AFI services list + knowledge base answers + official source URLs | Afifa | Afifa CC §IV.6, `chatbot_connaissances`, `chatbot_sources` |
| N6 | Investor personas + expected dialogue pattern (test scenarios) | Afifa | DALILA.pptx |
| N7 | Procurement legal rules: thresholds (art. 50), legal deadlines (art. 51–104), organ names, source hierarchy | Afif | procurement CC (.doc) |
| N8 | Deadline formulas actually used by AFI (J+1, J60, J90, J120, J120−45, 15-day evaluation, DG authorisation) | Afif | tracker `.xlsx` formulas |
| N9 | Annual procurement plan structure + rows (import target) | Afif | plan `.xlsx` |
| N10 | Late-penalty rule (rate per day, 5 % cap, excl. VAT) | Afif | penalties `.docx` |
| N11 | Brand colours + fonts for the UI | both UIs | brand charter |

## File-by-file treatment

Legend — **T3** full translation into FR/EN/AR · **X3** structured extraction in FR/EN/AR (fields, rules, codes; data rows left in their original language) · **R** reference only, no translation · **S** skip.

| File | Treat | Why / what we keep |
|---|---|---|
| Hackathon Agentic/Cahier des charges — … (Afifa).docx | **T3** ✅ done | Official Afifa brief: N1, N2, N5 |
| Cycle de vie…/CAHIER DES BESOINS FONCTIONNEL1 final.docx | **T3** ✅ [05] | Official Afif brief (4 modules): N1 |
| use case 2/CC_AFI_assistant AI vérifiée.doc | **T3** ✅ [06] | Detailed Afif spec with legal articles & deadlines: N1, N7 |
| Cycle de vie…/غرامات التأخير.docx | **T3** ✅ [09] | Penalty rule: N10 |
| Cycle de vie…/المخطط التقديري للصفقات … 2026.xlsx | **X3** ✅ [07] | Field dictionary + status vocab; rows kept in Arabic: N9 |
| use case 2/- version 1.1.xlsx | **X3** ✅ [08] | Field dictionary + deadline formulas: N8 |
| use case 2/as .xlsx | **S** | Byte-identical duplicate of version 1.1 |
| Dalila use case 1/afi.sql | **X3** ✅ [10] | Data dictionary, code values, row counts; data stays as is: N3, N5 |
| Dalila use case 1/cahier_charges/*.pdf (23) | **OCR → X3** ✅ [12] + `fr/zones/` | Per-zone rule sheets citing articles: N2, N4 |
| Dalila use case 1/DALILA.pptx | **X3** ✅ [11] | Pillars, personas, expected answer, do/don't: N6 |
| Dalila use case 1/Charte Graphique AFI.pdf | **R** ✅ [13] | Colours + fonts only (language-neutral): N11 |
| Hackathon Agentic/Cérémonie d'ouverture … ESPRIT.pdf | **R** ✅ [13] | AFI key figures + official web sources, folded into the overview |
| Cas d'usage 1.jpg, Cas d'usage 2.jpg | **R** | Same content as the ceremony slides 5 and 7 |
| AI 1.jpg | **S** | Title slide |
| AI 2.jpg, AI 3.jpg | **S** | Duplicates of Cas d'usage 1 / 2 |
| LOGO AFI.pdf, Dalila mascotte .png | **R** | Assets for the UI, not text |
| VIDEO-2026-10-18_Dalila.mp4 | **S** | 58 s promo, music only, no speech |
| equipes_salles.xlsx | **S** | Team/room list, not needed for the build |
| Agentic hackathon-…zip | **S** | Archive of the same folder |

## Gaps found (data the specs mention but we don't have)

- `zone_documents` in `afi.sql` references **61** zone CCs; only **23** were shared.
- The spec refers to `chatbot_etudes` (6 rows), auction tables and 24 `carte_v_*` views; none is in `afi.sql` (13 tables defined, 11 with data; `zone_kml` and `zone_indicateurs` are empty).
- `lots.LOT_PROMOTEUR` holds real company/person names in 5,249 rows — the spec says teams get an anonymised copy. **Treat as personal data; never expose or send to an external model.**
- Code meanings for `LOT_ETAT`, `LOT_ETAPE`, `LOT_NATURE`, `zone_type`, `niveau_id` are not documented anywhere in the files.
- Afif spec needs the AFI internal DG notes, procedure manual (art. 51), CCAG versions — not provided.
- `zones.prixunitaire` = 2022 for BIR EL KASSAA 2 (a year typed as a price); 0 for 4 shown zones.
- Tracker counts the 15-day evaluation deadline in **calendar** days; the Afif spec says 15 **working** days (DG note not provided).
- Annual plan: dates are free text, cost does not say excl./incl. tax (needed for art. 50 thresholds).
- AFI key figures differ between the ceremony, the KB and the website (100 vs 115 zones, 5,000 vs 6,000 firms).
- Brand charter repeats `#04B4E3` for the mid-blue swatch (RGB 44/137/170 → `#2C89AA`).
