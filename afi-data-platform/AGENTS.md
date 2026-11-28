# AGENTS.md: read this first (for the team's coding agents and the team)

This repo is the **data platform** of our AFI Agentic Hackathon project (28–29 Nov 2026). Everything below is the
current situation as of **26 Nov 2026**. The detailed reference is [README.md](README.md); this file says what you need
to know before you touch anything, what is decided, what is not, and the rules.

**Latest changes (26 Nov 2026), if you set up before:** `git pull`, then
- `resources/` (OCR texts, spec docs, team notes) is **now in the repo**: in your `.env`, change
  `RESOURCES_DIR=../resources` to `RESOURCES_DIR=resources` (no zip to fetch any more), then
  `docker compose up -d scheduler` so the container picks up the new mounts;
- run `cli doctor` (new): it checks your folders, files, `.env`, Docker and the database (section 4);
- `run-static` now stops at the first problem instead of loading half the data;
- Mac/Linux commands are in section 4; Tesseract is found on the PATH (no Windows path needed);
- after the JORT/TUNEPS update: `cli migrate`, then `cli run chunks`, then `docker restart afi-datapool-scheduler`.

## 1. The project in short

AFI (Agence Foncière Industrielle, Tunisia) wants two agents. This repo feeds both with **sourced, up-to-date data**.

**Afifa: the investor agent** (AFI calls it "Dalila"; we call it Afifa)
- Chats with investors in FR, AR, EN and Tunisian arabizi, by text and voice.
- Asks about the project: activity, area, budget, region, access needs.
- Drives the map: zooms, highlights zones and plots, adds markers and notes. The chat pop-up hides while she acts on the map.
- Gives a **compatibility score** between the project and a place. When the score is low, she kindly proposes better
  zones, e.g. a factory in Carthage is a poor fit, so she suggests industrial zones and regional-development zones with more aid.
- Explains benefits (APII, APIA, TIA), procedures and deadlines (4 months after the allocation letter, fence and build deadlines).
- Shows a 3D model of the project on the chosen plot, and hands over to an AFI adviser.

**Afif: the internal procurement agent**
- Imports the annual procurement plan and checks each row against the art. 50 thresholds.
- Tracks tenders (J0, J60, J90, J120, evaluation +15 days), sends alerts, computes late penalties (capped at 5 %).
- Answers staff legal questions citing the decree article, and drafts documents for a person to approve.
- Shows a management dashboard.
- Scope being discussed: tendering (passation) and the legal watch for real; contract execution as a fictional demo.

**Rules for both agents (non-negotiable):**
- Give the **source** of every fact (database row, zone-spec article and page, official page) and **when** it was refreshed.
- Say "I don't know" rather than invent. Never promise a price or an allocation.
- **Numbers come from the tools only** (section 5), never from a search passage or from the model.
- Never show personal or contract data. For neighbouring plots, show the sector only.
- Afif never decides, approves, signs, notifies or pays: everything is a draft for a person.
- Flag conflicts between sources; never pick one silently.
- Internal data stays private: no unauthorised external AI on AFI's internal data.

## 2. What is decided and what is not

| Decided (built here) | NOT decided yet (your choice, the data layer works with any) |
|---|---|
| PostgreSQL + PostGIS + pgvector, one database `afi` | The LLM (local or external) |
| Python pipelines + APScheduler in Docker | The embedding model (plug into `pipelines/core/embed.py`, then `cli embed`) |
| Schemas `territory`, `legal`, `knowledge`, `procurement`, `meta` | The compatibility-score formula and weights (inputs ready: `cli score`) |
| Data stored **as is** in its original language; the model summarises in the user's language | The 3D model source |
| A FR/AR/EN/arabizi label index (`territory.labels`, `knowledge.synonyms`) for cross-lingual search | The map library and the UI |
| Fixed tools for every number; search for text with citations | |
| Available plot = `LOT_ETAPE = 1 AND LOT_NATURE = 1` (awaiting AFI's confirmation) | |

## 3. What is in this repo, and what is NOT

The repo is **private**. The database is **not** shared through Docker or git: each person rebuilds it on their
machine (`run-static`, about 30 s) from two ingredients:

| Ingredient | Where it comes from | Must contain |
|---|---|---|
| `data-platform/` | `git clone` (this repo) | code, seeds, migrations, tests, and **`resources/`**: `_ocr_raw/` (OCR text of the 23 zone specs, one `.txt` per PDF), `fr/` `en/` `ar/` (our notes on AFI's documents, incl. spec docs `fr/05_…`, `fr/06_…`), `fr/zones/`, mind map, needs |
| `Agentic hackathon/` | AFI's Drive export (762 MB), received privately, **file and folder names unchanged** | `Chatbot Dalila/Dalila use case 1/afi.sql`, `.../cahier_charges/` (23 PDFs), the plan and tracker xlsx under `Cycle de vie des marchés publics/` |

The default layout puts the Drive export next to the repo:

```
<your folder>/
  Agentic hackathon/
  data-platform/       this repo (with resources/ inside)
```

- If the Drive export is elsewhere, set `AFI_SOURCE_DIR` in `.env` (full path, or relative to `data-platform/`). Both
  the pipelines and the Docker mounts read it. `RESOURCES_DIR` stays `resources`.
- **Do not redo the OCR** of the zone specs: the hand checks in `seed/zone_specs.yaml` refer to the text in
  `resources/_ocr_raw/`. A new PDF dropped in `inbox/` gets its OCR text written there; commit it with the matching seed.
- `resources/` holds the full text of AFI's zone specs and procurement specs: that is why the repo must stay private.
  It contains no investor names (scanned on 26 Nov 2026); only design-firm contacts printed in the zone specs.
- `docs/exigences.md` (the requirements notes) is **not** in the repo yet. One teammate has a copy that still uses the
  old schema names (`ref`, `juridique`, `docs`, `marches` → now `territory`, `legal`, `knowledge`, `procurement`).

Never commit: `.env`, `afi.sql`, AFI's original PDFs, xlsx/docx, `inbox/` contents, any database dump.
`.gitignore` blocks them; do not force-add. Never make the repo public: `resources/`, the seeds and the tests contain
AFI's documents and AFI-derived facts (internal procurement rules, tracker dates, counts).

## 4. Set up (once, about 5 minutes)

Needs Docker Desktop and Python 3.12. **Put the repo next to AFI's Drive export** (`Agentic hackathon/`, same parent
folder, names unchanged), or set `AFI_SOURCE_DIR` in `.env` to its full path. Otherwise Docker mounts an empty folder
and the load fails. Run `cli doctor` first: it checks the layout, the AFI files, the 23 OCR texts,
`.env`, Docker and the database, and prints the fix for each problem. `run-static` runs it too and stops at the first
error or failed source.

Windows (PowerShell):

```powershell
git clone https://github.com/AzizGh69/afi-data-platform.git data-platform
cd data-platform; copy .env.example .env; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt
docker compose up -d db; .venv\Scripts\python -m pipelines.cli doctor
.venv\Scripts\python -m pipelines.cli migrate; .venv\Scripts\python -m pipelines.cli run-static
docker compose up -d --build scheduler; .venv\Scripts\python -m pytest -q tests
```

Mac / Linux:

```bash
git clone https://github.com/AzizGh69/afi-data-platform.git data-platform
cd data-platform && cp .env.example .env && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
docker compose up -d db && .venv/bin/python -m pipelines.cli doctor
.venv/bin/python -m pipelines.cli migrate && .venv/bin/python -m pipelines.cli run-static
docker compose up -d --build scheduler && .venv/bin/python -m pytest -q tests
```

Done when: **100 tests pass** and http://127.0.0.1:8800/tools answers (some tests use the loaded AFI data).
- Change the passwords in `.env` (they only exist on your machine). The DB listens on `localhost:5433`.
- `cli checks --failed` right after setup shows `scheduler_ran_last_day` failing until the first scheduled run; that's normal.
- Only **one** scheduler per machine: the Docker one. Do not also run `cli serve`.

**If something fails, run `cli doctor` and read the `fix:` line under each `ERROR`:**

| doctor says | Meaning and fix |
|---|---|
| `Python packages missing` | Create the `.venv` (Python 3.12) and `pip install -r requirements.txt` into it; run doctor with that `.venv`'s python. |
| `AFI data folder not found` | The repo is not next to `Agentic hackathon/`. Move it, or set `AFI_SOURCE_DIR` in `.env`. |
| `<source>: missing <file>` | A file was renamed or is missing in the Drive export. Names must match `sources.yaml` exactly. |
| `OCR cache not found` / `OCR text missing` | `RESOURCES_DIR` in `.env` still says `../resources`: set it to `resources`, and `git pull`. Don't redo the OCR. |
| `warn resources/fr/05_… missing` | Same cause: Afif's spec passages won't be searchable until `RESOURCES_DIR=resources`. |
| `Docker … not running` / `database not reachable` | Start Docker Desktop, then `docker compose up -d db`; check `DATABASE_URL` in `.env`. |
| `warn Tesseract not found` | Only needed to OCR a **new** PDF in `inbox/`. Mac: `brew install tesseract tesseract-lang`. |

- `run-static` runs `doctor` first and **stops** on any error, then stops at the **first failed source** (later ones
  depend on it). Fix it and run `run-static` again; it is safe to re-run. `--force` ignores the doctor (avoid).
- If Docker was started before the folders were in place, it mounted **empty** folders: fix the layout, then
  `docker compose up -d --force-recreate scheduler`.

**CLI cheat sheet** (`python -m pipelines.cli <command>`; `.venv\Scripts\python` on Windows, `.venv/bin/python` on Mac/Linux):
`doctor` · `migrate` · `run-static [--force]` · `run <source_id>` · `event <id> '<json>'` · `freshness` · `checks [--failed]` ·
`search "<question>"` · `score "<activity>" <place>` · `embed` · `sources`.

## 5. How to use the data (the contracts)

**API** on `http://127.0.0.1:8800` (local only):

| Route | Use it for |
|---|---|
| `GET /tools` | List the fixed tools per agent, with their parameters |
| `GET /tools/<name>?...` | **Every number**: zones, plots, prices, bans, deadlines, thresholds, penalties. A missing, unknown or badly typed parameter, or an unknown zone/rule, gives HTTP 400 with the reason in `detail` |
| `GET /search?q=...&agent=afifa\|afif&code_zone=...&kinds=...&limit=8` | Text passages to explain and cite (RAG) |
| `GET /freshness` | When each source was last refreshed, and its state |
| `GET /checks?failed_only=true` | The 47 data checks (for the checker agent) |
| `POST /events/lot_status`, `POST /events/tender_step` | A plot is sold, a tender changes step |

**Tools** (`pipelines/core/tools.py`). Each returns `{tool, data, sources[{source_id, last_success, data_as_of, state}], notes[]}`.
The `notes` say what the agent must tell the user (unknown price, unverified OCR, open conflict): pass them on.

| Agent | Tool | Gives |
|---|---|---|
| Afifa | `search_zones(governorate, activity, min_area_m2, regional_dev, only_available, near, limit)` | Matching zones: available plots, price, aid status, distance from a place, activity banned or not. An activity outside the vocabulary gives `activity.recognised = false`, `activity_check` « unknown: activity not recognised » and an « activité non reconnue » note |
| Afifa | `zone_details(code_zone)` | Zone figures, map extent (GeoJSON), available plots (no owners), amenities, nearest services (OSM), governorate indicators (INS), rules, land procedure |
| Afifa | `zone_rules(code_zone, activity)` | Bans, deadlines, urbanism with article, page, PDF, `verified`; verdict `banned` / `not banned in the zone spec` / `unknown: no zone spec` |
| Afifa | `exchange_rate(currency, amount_tnd, kind)` | BCT average rate of the latest day; optional conversion (informative only) |
| Afifa | `lot_shapes(code_zone, only_available)` | Plot polygons as GeoJSON (no owner or contract field), available or not, sector only |
| Afifa | `score_inputs(activity, place \| code_zone, limit)` | Score inputs per nearby zone (ban, regional dev, price, distance, available plots); no formula |
| Afif | `procedure_for_amount(category, amount_tnd, tax, vat_rate)` | Art. 50: `call_for_tenders` / `simplified` / `below_simplified_range`. Thresholds are TTC: an HT amount needs `vat_rate` (percent, from the caller), else `procedure` is null and `status` = `needs_ttc_amount` |
| Afif | `procurement_plan(sheet, row_no, code_zone, procedure, limit)` | 2026 plan rows: subject, cost (kDT, HT/TTC unknown), duration, planned method/procedure/funding, planned months in step order, matched zone, import anomalies (`issues`) |
| Afif | `tender_deadlines(ref, row_no, code_zone, status, with_alerts, as_of)` | J0–J120, J120 − 45 alert, evaluation due (calendar and working days), open alerts, the tracker's raw dates (`tuneps_date`, `opening_at`, `sent_eval_date`, `report_date`, `committee_date`, `board_date`…) and `committee_no` / `committee_note`; `eval_days` and `needs_dg_authorisation` for the `as_of` day (default today); never the awardee or contract amount |
| Afif | `late_penalty(amount_ht, final_amount_ht, daily_rate, days_late)` | Capped penalty, as a draft |
| Both | `deadline(rule_id, trigger_date, unit_override)` | Due date from a trigger date, calculation detail (skipped weekends/holidays), article, status, open conflict with the other reading |
| Both | `deadline_rules(scope)` | Rule ids for `deadline` (procurement, zone fence/build, 4-month land rule), with `document` and `document_kind` (decree, internal_note, zone_spec…); `sources` lists only the sources of the rules returned |
| Afif | `tuneps_notices(kind, ref, limit)` | AFI public tenders and consultations; no staff names |
| Afif | `onmp_watch(since, kind, limit)` | New or changed ONMP/HAICOP publications (link, date, title, status), or an explicit "no new publication detected" |
| Both | `jort_watch(topic, limit)` | JORT issue entries and extraction status; keyword-based watch, not an exhaustive legal search |

**Search results** (`knowledge.chunks`) carry `citation`, `url`, `as_of`, `verified`, `lang`, `code_zone`, `page`, `tool`.
If `verified` is false, say "check the original". If `tool` is set, call that tool for the figures.

**Text versions (A-BF02, Q15).** Every legal rule a tool returns (`zone_rules`, `procedure_for_amount`, `late_penalty`)
and every legal passage from `/search` carries six fields. Only the first three describe the law:

| Field | Means | Today |
|---|---|---|
| `legal_version` | The text's version as published (original wording, or consolidated on a date) | Decree 2014-1039 as amended by 2018-416 (read in the JORT originals); `null` elsewhere = **unknown**: say so |
| `in_force_from` | The text's entry into force | Decree 2014-1039: 2014-06-01 (art. 193); `null` for the other texts |
| `version_source` | Where the two fields above were read (JORT issue, article, official link) | with them |
| `stored_revision` | Our copy counter: +1 each time the stored body changes | `1` everywhere |
| `stored_from` / `stored_to` | Day we loaded / replaced that copy | load day / `null` |

Tools also return `text_url` (official original, e.g. the JORT PDF on the HAICOP portal); decree passages in `/search` link to it. A question naming an article (« article 72 », « الفصل 104 ») gets that article first.
Never quote `stored_*` as the law's version or date. When `legal_version` is `null`, the tool adds a note saying so.
`legal_version` is filled by hand in `legal.texts` only from the original (JORT), never guessed.

**Direct SQL**: agents connect with the read-only roles `afifa_ro` / `afif_ro` (passwords in `.env`), never `afi_admin`.
`afifa_ro` sees `territory.public_*` views, `legal`, `knowledge`, `meta`; `afif_ro` sees `procurement`, `legal`, `meta`.
Nobody can read `territory.lots_private` (owners, contracts) through an agent role.

## 6. Who works where

| Part | Start from | Open decisions |
|---|---|---|
| RAG / Afifa's chat | `/search` + `/tools`; `pipelines/core/search.py` | Embedding model (`pipelines/core/embed.py`, `cli embed`), LLM, prompt |
| Afifa's map + 3D | `zone_details` (extent, centre), `lot_shapes` tool (plot polygons as GeoJSON), `territory.map_zones` | Map library, 3D source, UI |
| Compatibility score | `score_inputs` tool or `cli score "usine plastique" Carthage` (`pipelines/core/score_inputs.py`) | Formula and weights |
| Afif's agent + dashboard | Afif tools, `procurement.*` tables and views, `/search?agent=afif` | LLM, dashboard UI |
| Checker agent | `/checks`, `/freshness`, `seed/checks.yaml` | What else to check |
| Data platform | `sources.yaml`, `pipelines/sources/`, `seed/` | JORT and TUNEPS connected, with important caveats in section 8 |

## 7. How to change things safely

- **New tool**: add a function in `pipelines/core/tools.py` returning `_out(...)`, register it in `TOOLS` and `AGENT_TOOLS`, add a test. It appears at `/tools/<name>` automatically.
- **New source**: a module in `pipelines/sources/` (fetch → parse → load, see `pipelines/core/source.py`), an entry in `sources.yaml` with trigger and `stale_after`, then `cli run <id>`. If it changes text, re-run `chunks`.
- **Schema change**: a new numbered file in `db/migrations/` (never edit an applied one), then `cli migrate`.
- **New AFI data**: drop it in `inbox/` or run the matching source; update the expected numbers in `seed/checks.yaml` in the same commit.
- **Before pushing**: `pytest -q tests` and `cli checks --failed` must stay green (except the scheduler check on a fresh machine).
- After changing Python code, restart the API: `docker restart afi-datapool-scheduler`.

## 8. Known gaps and open questions (say them, don't hide them)

- **Availability rule awaits AFI's confirmation.** `LOT_ETAPE = 1 AND LOT_NATURE = 1` matches AFI's public map on 14 zones (894 plots). 75 such plots already have a sold area; zone 88888 seems to duplicate Gabès 931101/931102/931104.
- **Zone rules come from OCR.** Checked on the PDFs only for the 10 demo zones (deadlines and bans): Kef extension, Kef Oued Rmal, Ras El Marj, Staftimi, Kasserine, Kastilia, Béni Khalled, Mghira 1/2/3. COS, height and CUF are unverified everywhere.
- **Only 23 of 185 zones have a zone spec.** Elsewhere, bans are unknown (`has_zone_spec = false`).
- **AFI's knowledge base** (`kb_qa`) is kept as is, except sourced fixes in `seed/kb_corrections.yaml` (entry 3: phone digit groups reversed), applied by `afi_dump` while the error is still in AFI's text.
- **Prices**: up to 75 zones have no price, so the agent must say it doesn't know. 37 zones have no coordinates.
- **Decree texts** in `seed/legal.yaml` are summaries from AFI's spec [06], not the JORT text (`verified = false`). Decree 2014-1039 now has its version and entry into force, read in the JORT originals on the HAICOP portal (`version_source`); amendments after 2018-416 are not checked. The other texts have no known legal version (Q15).
- **Open conflicts** (in `legal.conflicts`): evaluation in 15 calendar days (AFI's sheet) vs working days (DG note); plan costs HT or TTC; the 4-month rule vs the zone deadlines.
- **ONMP** (marchespublics.gov.tn) is fetched without certificate verification because its certificate expired on 16 Nov 2026. This applies to that host only (`NO_TLS_CHECK` in `pipelines/core/fetch.py`); remove it once the certificate is renewed. Never add other hosts without the team's approval.
- **Dump pages** were crawled by AFI on 23 Oct 2026; live sources refresh the sites they cover (not FIPA yet).
- **Holidays**: religious dates are estimates; the calendar covers 2026–2027.
- **Connected on 26 Nov 2026**: BCT exchange rates (`fx_rates`, weekdays), INS indicators per governorate (`regional_indicators`, monthly: population 2026, active and employed population 2016, unemployment rate **derived by us** from those), OpenStreetMap nearest services (`osm_services`, monthly, ODbL).
- **JORT upgrade:** run `cli migrate` then `cli run chunks` after pulling, before agents read `knowledge.chunks` directly; restart the scheduler after Python changes. `/search` rejects stale unverified JORT article chunks, but direct SQL can see stale chunks until rebuilt.
- **JORT and TUNEPS** were connected on 26 Nov after the user approved anonymous public TUNEPS endpoints and the best available JORT method. TUNEPS's undocumented API can change; verification remains enabled with the host's missing intermediate CA. Only public AFI notices are kept, without staff names. JORT replays public WinDev form posts over HTTP; the last five issues are checked, with no older backfill; the newest issue is skipped with a note (`last_note` in `/freshness`) while IORT does not list its texts yet, and retried at the next run and a title-keyword filter that can miss relevant texts. HTTP is not transport-authenticated. JORT's PDF button may return whole pages containing adjacent texts, not just the selected text. Extracts are unverified, may contain personal names, and are not indexed in RAG until a person verifies and isolates the target text; do not send raw extracts to an external model. They must not be treated as complete or as proof of an effective date. `jort_watch` lists titles and extraction status; check the original. Row identity is issue year, issue number and list position; if a title at a position changes, the source stops for manual reconciliation.
- **Two zones have wrong coordinates in AFI's data**: 930904 Menzel Bourguiba 2 (lon = lat = 37.1468) and 931303 Bounamcha Tataouine (10.0, 32.0). `territory.zone_location_ok()` flags them; tools return no distance for them and `zone_details` warns. Their service distances (from AFI) are wrong too. Question for AFI.
