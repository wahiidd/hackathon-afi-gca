# AFI data pool: base data + pipelines for Afifa and Afif

> **New here (person or coding agent)? Read [AGENTS.md](AGENTS.md) first**: the situation, setup, contracts, rules and open questions.

One PostgreSQL database (PostGIS for the map, pgvector for future vectors) holds everything both agents read.
A small Python service keeps each source current on its own trigger. The LLM, the embedding model, the score
formula, the 3D source and the UI are **not decided yet**; the data layer works with any choice.

## The 5 data categories (one database schema each)

| Schema | In one sentence | Main tables | Read by |
|---|---|---|---|
| `territory` | Where things are | `zones` (185), `lots` (6,579, public columns), `lot_shapes` (5,354 polygons), `amenities`, `services`, `places`, `activities`, `zone_aliases`, `labels` | Afifa (Afif: zone link) |
| `legal` | What the rules are, with the article that says so | `texts`, `articles` (as is, versioned), `rules` (threshold, deadline, zone_ban, zone_obligation, zone_urbanism, penalty, procedure_step), `conflicts`, `holidays` | **both** |
| `knowledge` | What Afifa knows and learns | `kb_qa`, `official_pages`, `chunks` (search index), `synonyms`, `questions` + `needs` (anonymised), `learned_additions` | Afifa (Afif: legal chunks) |
| `procurement` | What AFI buys and where each tender stands | `plan_2026`, `tenders`, view `tender_deadlines`, `alerts`, `penalty_cases` | Afif |
| `meta` | Where each fact came from and how fresh it is | `sources`, `pipeline_runs`, view `freshness` | both |

Every row carries `source_id` and `fetched_at`, so an answer can say "source X, updated on …".

**Privacy:**
- Plot owners, contracts and investor ids live only in `territory.lots_private`, which no agent role can read.
- Afifa's role (`afifa_ro`) sees `public_*` views, `legal`, `knowledge` and `meta`.
- Afif's role (`afif_ro`) sees `procurement`, `legal` and `meta`.
- User questions and needs are anonymised on load.

**Languages:**
- Data is stored **as is**, in its original language.
- `territory.labels` and `knowledge.synonyms` are a FR/AR/EN/arabizi **index**, not a translation. That's why "oil mill", "huilerie", "معصرة" and "ma3sra" find the same rules and the same pages.

## Run it

**Folder layout first.** The repo folder must sit **next to** AFI's Drive export (or set `AFI_SOURCE_DIR` in `.env`
to its full path). Our `resources/` folder is inside the repo (`RESOURCES_DIR=resources`):

```
<your folder>/
  Agentic hackathon/   AFI's Drive export, file names unchanged (received privately)
  data-platform/       this repo
    resources/         _ocr_raw/ (23 OCR texts), fr/ en/ ar/ (our notes, spec docs 05, 06), mind map
```

If the Drive export is missing, Docker silently mounts an **empty** folder and the load fails later. `cli doctor` checks all
of this (folders, the 4 AFI files, the 23 OCR texts, `.env`, Docker, the database) and says how to fix each problem.

Windows (PowerShell):

```powershell
copy .env.example .env; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt
docker compose up -d db
.venv\Scripts\python -m pipelines.cli doctor
.venv\Scripts\python -m pipelines.cli migrate
.venv\Scripts\python -m pipelines.cli run-static
.venv\Scripts\python -m pytest -q tests
docker compose up -d --build scheduler
.venv\Scripts\python -m pipelines.cli checks
```

Mac / Linux:

```bash
cp .env.example .env && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
docker compose up -d db
.venv/bin/python -m pipelines.cli doctor
.venv/bin/python -m pipelines.cli migrate
.venv/bin/python -m pipelines.cli run-static
.venv/bin/python -m pytest -q tests
docker compose up -d --build scheduler
.venv/bin/python -m pipelines.cli checks
```

- The first line is for the first run only.
- `run-static` runs `doctor` first and **stops** at the first error or failed source (later sources depend on earlier
  ones); `run-static --force` ignores the doctor's verdict. It loads everything from an empty database in about 30 s.
- Tesseract is only needed to OCR a **new** zone-spec PDF dropped in `inbox/` (the scheduler image has it).
  Mac: `brew install tesseract tesseract-lang`; it is found on the PATH, or set `TESSERACT` in `.env`.
- `pytest` runs 100 tests, including adapter regressions (some require the loaded local AFI database).
- **The `scheduler` container** runs every live source on its trigger, and keeps running after a reboot (`restart: unless-stopped`).
  - It serves the API on `127.0.0.1:8800` (local only): `GET /freshness`, `GET /search`, `GET /checks`, `GET /jobs`, `POST /events/<id>` and `POST /run/<id>`.
  - Its logs: `docker logs -f afi-datapool-scheduler`.
  - Don't also run `cli serve` on the host: two schedulers would run every job twice.

## For the RAG and the checker agent

**Read `knowledge.chunks`** (or call `GET /search`). Each chunk has everything an answer needs to cite it:

| Column | Meaning |
|---|---|
| `text` | Original language. Zone-spec chunks are cleaned of OCR noise; `legal.articles` keeps the raw text. |
| `citation`, `title`, `url` | What to show as the source. `url` is the web page, or the PDF path under `afi-shared/`. |
| `as_of` | When the content was captured from its source (AFI's crawl date for dump pages, the fetch time for live pages), not our load time. |
| `verified` | Legal content checked by a person on the original. If false, add "check the original". |
| `lang` | Detected language: `fr`, `ar`, `en`, or `fr+ar`. |
| `agents` | `afifa` and/or `afif`. |
| `doc_kind` | `legal_article`, `legal_rule` (thresholds, deadlines, bans, penalties in words), `official_page`, `kb_qa` or `spec_doc`. |
| `code_zone`, `page` | The zone a zone-spec chunk belongs to, and its page in the original PDF. |
| `tool` | The fixed tool that gives the exact numbers (e.g. `zone_rules?code_zone=931804`). Never quote a figure from a chunk. |

- **Search** (`pipelines.core.search.search(q, agent, limit, kinds, code_zone)` or `GET /search?q=...&agent=afifa&code_zone=931804`):
  - `code_zone` leaves out the zone specs of other zones (texts with no zone stay in) and ranks that zone first.
  - Concepts are found in FR/AR/EN/arabizi labels and topics.
  - A chunk scores one point per concept it matches, so "huilerie Kef" ranks the Kef ban first.
  - The index ignores accents and folds Arabic letter variants.
  - Once `cli embed` has run with a model, vector results are merged in automatically.
- **Tools for numbers** (`pipelines/core/tools.py`, `GET /tools` lists them, `GET /tools/<name>?...` runs one). Typed arguments only, no free SQL from the model; on the API, a missing, unknown or badly typed parameter (`min_area_m2=abc`) gives HTTP 400 with the reason, never 500. Each returns `{tool, data, sources: [source_id, last_success, data_as_of, state], notes}`:

  | Agent | Tool | Answers |
  |---|---|---|
  | Afifa | `search_zones(governorate, activity, min_area_m2, regional_dev, only_available, near, limit)` | Zones with available plots, price, aid status, distance from a place, and whether the activity is banned. |
  | Afifa | `zone_details(code_zone)` | Figures, map extent, available plots (no owner), amenities, nearest services, rules in short, land procedure in regional-development zones. |
  | Afifa | `zone_rules(code_zone, activity)` | Bans, fence/build deadlines and urbanism values with article, page, PDF and `verified`; verdict `banned`, `not banned in the zone spec` or `unknown: no zone spec`. |
  | Afifa | `exchange_rate(currency, amount_tnd, kind)` | BCT average rate (interbank or manual change) of the latest published day; optional conversion. Informative only. |
  | Afifa | `lot_shapes(code_zone, only_available)` | The zone's plots as a GeoJSON FeatureCollection (WGS84) with plot number, areas, available or not, sector only; never an owner, investor or contract field. |
  | Afifa | `score_inputs(activity, place, code_zone, limit)` | Inputs of the compatibility score (same as `cli score`): activity and ban category, place (industrial or not) or AFI zone, nearest zones with ban, regional development, price, distance, available plots, zone spec on hand. No formula. |
  | Afif | `procedure_for_amount(category, amount_tnd, tax)` | Art. 50: `call_for_tenders`, `simplified` or `below_simplified_range` (no rule in our data: ask the team). Flags the HT/TTC question. |
  | Afif | `tender_deadlines(ref, row_no, code_zone, status)` | J0, J60, J90, J120, J120 − 45 alert, evaluation due (calendar and working days), open alerts. |
  | Afif | `late_penalty(amount_ht, final_amount_ht, daily_rate, days_late)` | Rate × amount × days, capped at 5 %; a draft for a person to validate. |
  | Both | `deadline(rule_id, trigger_date, unit_override)` | Due date of a legal, internal or zone deadline (`legal.rules`) from its trigger date: calendar, working days (weekends and `legal.holidays` skipped, each listed) or months; article and source, status `active` / `to_confirm`, the other reading of an open conflict (15 calendar vs working days), holidays unknown after 2027. |
  | Both | `deadline_rules(scope)` | The rule ids `deadline` knows, with duration, unit, trigger event, article and status. |
  | Afif | `tuneps_notices(kind, ref, limit)` | AFI's public TUNEPS notices, without staff names. |
  | Afif | `onmp_watch(since, kind, limit)` | ONMP/HAICOP portal watch (A-ANX1): pages new or changed since a date (default 7 days) with link, kind, title, reference, buyer, publication date, `review_status: to_review`; or `result: no new publication detected`. The first run is the baseline, never news; winners' names are never read. |
  | Both | `jort_watch(topic, limit)` | Recent JORT issue titles and extraction status, filtered by topic. |

  The notes carry what the agent must say: unknown price, unverified OCR, open conflicts between sources.
- **Search and AFI's services**: a question naming one of AFI's services (labels of kind `service` in `seed/vocabulary.yaml`: land status certificate, mortgage certificate, final deed, leasing sale authorisation, certified copy, release, auction, plot acquisition) or the topics documents, procedure, contact, company creation, investment declaration, puts AFI's own Q&A (`kb_qa`) first for Afifa.
- **Freshness** (`meta.freshness` or `GET /freshness`): state per source, with `ok`, `stale` (older than its `stale_after`), `failing`, `never loaded` or `not connected yet`.
  - It shows `last_success` (when the pipeline last ran fine) and `data_as_of` (the date of the data itself, e.g. the dump was generated on 13 Nov 2026).
- **Data checks** (`seed/checks.yaml`, run with `cli checks`, `GET /checks` or `SELECT * FROM meta.run_checks()`): 46 checks (counts, citations, privacy, freshness, JORT extracts and scheduler running), each with `error` or `warning` severity.
  - When AFI sends new data, update the expected numbers there.

Other commands:

| Command | What it does |
|---|---|
| `run <source>` | Runs one source now. |
| `event lot_status '{"lot_id":3,"state":5}'` | Fires an event source with that payload. |
| `freshness` | Shows when each source was last refreshed. |
| `score "usine plastique" Carthage` | Prints the inputs for the compatibility score. |
| `search huilerie` | Cross-lingual search over the chunks. |
| `checks [--failed]` | Runs the data checks: actual vs expected. |
| `embed` | Adds vectors with the model set in `.env` (`EMBED_PROVIDER=none` by default). |

## Sources and triggers (`sources.yaml`)

| Source | Category | Trigger | What it brings |
|---|---|---|---|
| `afi_dump` | territory + knowledge | manual / new dump in `inbox/` | afi.sql: zones, lots, shapes, amenities, services, KB, 150 official pages, questions, needs |
| `legal_seed` | legal | manual | Decree 2014-1039 thresholds and deadlines, penalty rule, tracker rules, conflicts, holidays (`seed/legal.yaml`) |
| `vocabulary` | territory | manual | Zone aliases, places (incl. Carthage = not industrial), activities, FR/AR/EN/arabizi labels (`seed/vocabulary.yaml`) |
| `zone_specs` | legal | manual / new PDF in `inbox/` | 23 zone specs: 1,413 articles as is, ban / obligation / urbanism rules |
| `annual_plan`, `tender_tracker` | procurement | manual / new xlsx in `inbox/` | 2026 plan (26 + 5) and tracker (39 rows); deadlines recomputed, alerts |
| `procurement_guides` | legal | manual | 6 public procurement guides from `AFI_SOURCE_DIR/data` (`seed/procurement_guides.yaml`): HAICOP general, TUNEPS and supplies guides, ONMP SME guide (doctrine, rank 2); OECD SME and risk guides (reference, rank 5). One `legal.articles` row per page (`number` = `p. N`), text layer or Tesseract ara+fra when a page is unreadable; cache in `resources/_ocr_raw/guides/`. Build the cache: `python -m pipelines.sources.procurement_guides` (see its docstring) |
| `chunks` | knowledge | after any text change | Search index (about 3,200 chunks, incl. one per legal rule) |
| `afi_site` | territory | daily 05:00 | www.afi.nat.tn |
| `afi_map` | territory | every 6 h | afi.e-industrie.gov.tn (availability) |
| `apii_pages`, `tia_pages`, `apia_pages` | knowledge | weekly + **on announcement** | Investment, benefits, support |
| `sicad_pages` | knowledge | weekly + on announcement | Administrative procedures |
| `formalites_archive` | knowledge | monthly | formalites.industrie.gov.tn |
| `incentives_announcement`, `procedure_announcement` | legal | daily | Watch news pages for keywords (décret, incitations, منحة…). A new item re-runs the "on announcement" sources. |
| `onmp_watch` | legal | weekdays 06:00 | ONMP/HAICOP portal (Afif). Fetched without certificate check: its certificate expired on 16 Nov 2026 (`NO_TLS_CHECK` in `pipelines/core/fetch.py`; remove when renewed). |
| `lot_status`, `tender_step` | territory / procurement | event | `POST /events/...` from AFI's app or a person |
| `inbox_scan` | all | daily 06:30 | Drop folder: new zone-spec PDF (OCR), dump or Excel |
| `fx_rates` | knowledge | weekdays 09:00 | BCT average exchange rates (interbank and manual change) → `knowledge.fx_rates` |
| `regional_indicators` | territory | monthly | INS data portal API (base C_NSO): population, active and employed population per governorate; unemployment rate derived → `territory.region_indicators` |
| `osm_services` | territory | monthly | One Overpass query for Tunisia; nearest service of 11 categories per zone → `territory.services` (zones with implausible coordinates skipped) |
| `jort` | legal | daily 07:30 | Latest five IORT issue lists; topic-matching PDF page extracts, unverified and excluded from search until verified. |
| `tuneps_notices` | procurement | daily 07:45 | AFI public tenders and consultations through TUNEPS's undocumented anonymous portal API; staff names excluded. |

## Things to check before quoting (data gaps)

- **Existing installations:** after pulling the JORT safety changes, run `python -m pipelines.cli migrate` then `python -m pipelines.cli run chunks` before allowing agents to query `knowledge.chunks` directly. The `/search` API independently rejects stale unverified JORT article chunks, but direct SQL can see stale rows until the rebuild. Restart the scheduler after updating Python code.
- **JORT watch is not exhaustive:** French title keywords and only the five most recent issues; older issues are not backfilled, and a long outage can leave a gap. IORT uses plain HTTP, so transport authenticity is not guaranteed. The WinDev PDF button may return entire pages containing adjacent texts and personal names: extracts are **not** necessarily the selected text or complete, and are excluded from RAG until a person verifies and isolates the target text. Do not send raw extracts to an external model. Check the original; publication date is not necessarily effective date. If the title at an issue row changes, ingestion stops for reconciliation. `jort_watch` exposes the listing and extraction status, not a verified legal conclusion.
- **TUNEPS:** the anonymous portal API is undocumented and may change; it is read-only and limited to public AFI notices. Certificate verification stays on with the host-specific intermediate certificate. Listing and pagination are not proof of all procurement data, and the internal tracker remains a separate source.

- **Zone rules come from OCR** (`verified = false`), except what a person checked on the PDF images (`verified:` in `seed/zone_specs.yaml`).
  - **Checked on 2026-11-26 for the 10 demo zones** (Kef extension, Kef Oued Rmal, Ras El Marj, Staftimi, Kasserine, Kastilia, Béni Khalled, Mghira 1/2/3): fence and build deadlines and the activity bans. COS, height and CUF are still unverified.
  - **A ban list that starts with "toutes les activités industrielles"** belongs to a *centre de vie* sub-zone and is ignored. So oil mills are **not** banned in the industrial parts of Kef Oued Rmal, Kasserine and Kastilia.
  - **Storage** counts as banned only in a "forbidden" list. Where the list says "en dehors de la zone …", the ban is marked `conditional`.
- **Procurement guides are not law:** HAICOP/ONMP guides (rank 2) explain the decree and OECD studies (rank 5) give context; neither overrides a JORT text (rank 1). Their pages are `verified = false`; OCR'd pages (tag `ocr`) may misread Arabic letters, figures and tables: check the PDF page before quoting a figure.
- **Article texts are summaries:** the bodies for Decree 2014-1039 in `seed/legal.yaml` are summaries from AFI's spec [06], not the JORT text.
- **Available plot = `LOT_ETAPE = 1` and `LOT_NATURE = 1`**, defined once in `territory.lot_is_available()` and used by `public_lots.available`, `public_zones.lots_available` and the score.
  - It matches AFI's public map on 14 zones (e.g. Oueslatia 17 of 19, Gabès I & II & III 159 of 336), but **AFI still has to confirm the codes**.
  - It gives 894 available plots. The old approximation ("sold area = 0") gave 1,899.
  - 75 plots are at stage 1 but already have a sold area: a question for AFI.
  - Zone 88888 "Gabès I & II & III" seems to group three zones that also exist on their own (931101, 931102, 931104), so a list could show Gabès twice. Also to check with AFI.
  - `LOT_ETAT` is still undocumented.
- **Bans unknown for 162 zones:** only 23 of the 185 zones have a zone spec, so their activity bans are unknown (`has_zone_spec = false`).
- **Unverified zone aliases:** some aliases are assumptions, marked in `seed/vocabulary.yaml` (Kasserine 2, Golaa 1, Bouficha extension, Menzel Temime). Om Laadham is not in `zones`.
- **Holiday dates:** religious holidays are estimates (`movable = true`). The calendar covers 2026–2027; add 2028 before the end of 2027 (a data check warns when fewer than 8 holidays lie ahead).
- **Dump pages are a month old:** the 150 pages in AFI's dump were crawled on 23 Oct 2026. The live sources refresh the pages of the sites they cover; FIPA has no live source yet.
- **Wrong coordinates in AFI's data:** 930904 Menzel Bourguiba 2 (lon = lat) and 931303 Bounamcha Tataouine (10.0, 32.0); see `territory.zone_location_ok()`.
- **INS indicators:** the latest regional active/employed population is from 2016, so the unemployment rate (derived by us) is a 2016 figure.
- **Re-run counts:** re-running `afi_dump` rewrites the 5,354 shapes (no key in the dump), so "changed" counts them every time.
