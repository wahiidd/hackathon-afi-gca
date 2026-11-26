---
language: en (summary; French source excerpts in fr/zones/)
document: Zone rules — summary
source: "Chatbot Dalila/Dalila use case 1/cahier_charges/*.pdf" (23, OCR)
---

# Zone specifications (23) — rules for Afifa

**Use:** pillar 1 "allowed / forbidden activities" and answers on buyer obligations (needs N2, N4). Source: OCR (Tesseract fra+ara) of the 23 scanned PDFs; the French source excerpts are in `fr/zones/`. **Every value comes from OCR: check it on the PDF before quoting it as final.** The `zone_documents` table lists 61 specs; 38 were not supplied.

## ⚠ Key finding for testing

15 of the 23 specs (almost all from 2010 onwards) **ban tanneries and oil mills** (art. 1 of the urbanism regulation). The deck's example ("olive-oil processing unit near Sfax") must therefore trigger a check: Afifa has to read each proposed zone's spec and drop the zones that ban the activity.

## Comparison table

| Code | Zone | Year | Regional dev. | Price TND/m² | Fence (months) | Building | COS max | Height | CUF | Tanneries / oil mills banned | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 930207 | Mghira 1 | 1999 | no | 100 | 12 (from possession) | 3 years | — | 12 m (R+2) | 1.5 | ? (not readable) | old template; no Titre V article split |
| 930208 | Mghira 2 | 2002 | no | 100 | 6 | 18 months | 0.50 | 12–15 m (R+1…R+3) | 1.5 | ? (not readable) |  |
| 930209 | Mghira 3 | 2010 | no | 100 | 6 | 18 months | 0.50 | 12–15 m (R+3) | 1.5 | yes |  |
| 930301 | Ariana Aéroport | 1997 | no | 100 | 12 (from building permit) | 3 years | — | R+2…R+4 | 1.5 | ? (not readable) | old template; unbuilt lots resold at public auction |
| 930302 | Kalaat El Andalous | 2013 | no | 50 | 6 | 18 months | 0.50 (min 0.30) | 12 m (R+2) – 15 m (R+3) | 1.2 | yes |  |
| 930506 | Soliman | 2004 | no | 70 | 6 | 18 months | 0.50 (min 0.25) | 8 m (R+1) – 12 m (R+2) | 1.5 | yes |  |
| 930902 | Ghazela | 2002 | yes | 32 | 12 (from acquisition) | 3 years | — | 14 m | — | ? (not readable) | old template |
| 930918 | Utique | 2019 | no | 70 | 6 | 3 years | — | 13 m (R+2) – 20 m (R+4) | 1.2–2.0 | yes | new template (UI zones); extra bans |
| 931208 | Béni Khalled | 2017 | no | 100 | 6 | 3 years | — | 13 m (R+2) – 20 m (R+4) | 1.2–2.0 | yes | new template; extra bans |
| 931301 | Kasserine | 2011 | yes | 32 | 6 | 18 months | 0.40–0.50 (min 0.30) | 12 m (R+2) – 15 m (R+3) | 1.35–1.6 | yes |  |
| 931402 | Kairouan 2 | 2010 | yes | 32 | 6 | 18 months | 0.40–0.50 | 12–14 m (R+1/R+2) | 1.5 | yes |  |
| 931803 | El Krib | 2020 | yes | 32 | 6 | 18 months | 0.50 (min 0.30); D: 0.40 | 14 m (R+2) – 16 m (R+3) | 1.5 | yes | sub-zones A large / B medium / C small lots / D centre de vie / V green |
| 931804 | Le Kef extension | 2018 | yes | 32 | 6 | 3 years | 0.50–0.60 | 15 m (R+3) | 1.2–1.8 | yes |  |
| 9318300 | Le Kef Oued Rmal | 2018 | yes | 32 | 6 | 18 months | 0.40–0.50 | 14–18 m (R+3/R+4) | 1.5 | yes | sub-zones A/B/C |
| 931897 | Jelma | 2021 | yes | 45 | 12 | 36 months | — | 15–20 m (R+4) | 1.2–1.8 | yes | new template; extra bans |
| 931900 | Lassouda | 2015 | yes | 32 | 6 | 18 months | 0.40–0.50 (min 0.30) | 15–19 m (R+2/R+3) | 1.5 | not found | no tannery/oil-mill ban found |
| 932107 | Sbikha 1 | 2020 | yes | 50 | 12 | 36 months | — | 15–20 m (R+3) | 1.2–1.8 | yes | new template; extra bans |
| 932108 | Sbeitla | 2013 | yes | 32 | 6 | 18 months | 0.40 | R+2 | 1.2 | ? (not readable) | OCR poor (Arabic-heavy pages) |
| 932112 | Korba | 2017 | no | 70 | 6 | 3 years | — | 13–15 m (R+2/R+3) | 1.2–1.8 | yes | new template; extra bans |
| 932114 | Kastilia (Tozeur) | 2018 | yes | 35 | 12 | 36 months | 0.50 | 12–16 m (R+1…R+3) | 1.2–1.6 | yes |  |
| 932117 | Golaa (Kébili) | 2015 | yes | 32 | 6 | 3 years | 0.30–0.65 (OCR) | 12 m (R+2) – 18 m (R+4) | 1.2–2.5 (OCR) | not found | no tannery/oil-mill ban found |
| 932119 | Ras El Marj | 2022 | no | 70 | 6 | 3 years | 0.50 | 15–20 m (R+3) | 1.2–2.0 | yes | new template; extra bans |
| 932128 | Staftimi (Kébili) | 2017 | no | — | not found | not found | 0.50–0.60 | 15–20 m (R+3) | 1.8 | not found | 97-page study + regulation; acquirer deadlines not found |

Deadlines run from signature of the sale contract unless stated otherwise. COS = ground-floor area / plot area; CUF = total floor area / plot area.

## Common clauses (standard template, quote with the zone's article)

### Titre IV — buyer obligations

| Art. (El Krib) | Rule |
|---|---|
| 20 | Keep the allocation: use the plot only for the authorised project; any change of activity needs the developer's (AFI) prior agreement, which may require an impact study. |
| 21 | Keep the buildings' use: any change needs the developer's opinion and an amended building permit. |
| 23 | Building permit from the local authority before any construction; COS extensions shown in phases. |
| 24 | Fence within 6 months (12 in some zones) and build within 18 months (36 months / 3 years in others) — see table. |
| 25 | Extension only for force majeure; technical or financing difficulties are not force majeure. |
| 26 | Forfeiture of rights if the legal deadlines for starting production are missed (Law no. 97-31 of 20 May 1997 amending Law no. 91-37 of 8 June 1991 creating AFI, art. 2, 5th). |
| 35 | Nuisance and pollution: remove the sources; risky projects need approval by the competent authority; fume treatment mandatory; solid-waste storage set by the administration. |

### Titre V — urbanism regulation (per sub-zone)

| Art. | Standard rule |
|---|---|
| 1 | **Forbidden:** housing (except guard lodging); temporary buildings; waste and scrap depots; quarries; on-site material extraction; boreholes/wells without authorisation; concrete plants; **tanneries and oil mills** (2010+ template). The 2017+ template adds: polluting activities along main roads, office-only buildings, shops, large retail, fuel stations outside zone UIb. "Centre de vie" sub-zone: all industrial activities. |
| 2 | **Allowed under conditions:** classified and non-classified industrial plants after a nuisance inventory and ANPE (environment agency) authorisation; guard lodge (≤ 16 m², < 3 m); in the centre de vie: head offices, bank branches, services. |
| 5 | Plot size per sub-zone (e.g. El Krib: A > 4,000 m², B 1,500–2,250 m², C < 1,000 m²). |
| 6–8 | Setbacks: internal road 10 m (large plots) / 5 m (small); public works h/2 (min. 10 or 5 m); side boundaries H/2 (min. 5 m); small plots paired two by two. |
| 9 / 10 / 14 | COS max (often 0.50, min 0.30 at permit stage); max height; CUF — see table. |
| 12 | Parking on the plot (≥ 15 % of area): 1 space / 30 m² offices, 1 / 50 m² workshops, 1 / 100 m² warehouses; no parking on the road. |
| 13 | Open space ≥ 50 % of the plot (60 % in centre de vie; 40 % in some templates); planted area ≥ 10 % (25 % in centre de vie). |

## How Afifa should use it

- Answer citing zone + article (e.g. "El Krib spec, Titre V, art. 1"), never a generic rule without a source.
- If the zone's spec is not available (38 zones), say so and offer an AFI adviser.
- Source excerpts (French) are in `fr/zones/<code>_<zone>.md`, ready for indexing (RAG).
