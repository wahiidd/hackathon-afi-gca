# Hackathon context: AFI Agentic Hackathon

Last updated: 2026-11-25.

**Sources:**
- The Notion page "🚀 Launch Notes" (info-session notes plus our own ideas).
- Every file in the Drive folder "Agentic hackathon", processed into [resources/](resources/README.md).

**Tags used below:**
- *(assumption)* marks my own reading of something that was not stated.
- **[session]** marks points from the Launch Notes that are not in AFI's official documents.

## Essentials

| | |
|---|---|
| Event | AFI Agentic Hackathon, organised by AFI with ESPRIT and IHEC Carthage |
| Dates | **28 & 29 November 2026, 14:00**, at ESPRIT (Tunisia). The info session was on 24 Nov 2026. |
| Our team | Salle A11 |
| Client | **AFI**, the Agence Foncière Industrielle: a public body created on 14 April 1973 under the Ministry of Industry, Mines and Energy. It acquires land, develops it into industrial zones and sells serviced plots. ("AFII" in the notes was a typo.) |
| AFI key figures | The sources disagree, so always cite one source. Ceremony: 115 zones, 3,067 ha, 5,000+ firms. KB: 115 zones, 3,000+ ha, 6,000+ firms. Website: 100 developed zones, 9 in progress, 33 planned. |

## The two agents

**Naming:** our team calls them **Afifa** and **Afif**.

- AFI's official documents call the investor agent **"Dalila"**: the specification, the deck, the mascot and the "Chatbot Dalila" folder.
- File names and quotes from AFI sources keep "Dalila".
- Our earlier working name for the internal agent was "Dali".

| Agent | AFI use case | Audience | Role |
|---|---|---|---|
| **Afifa** (عفيفة) | **Use case 1**: investor advice | External: investors on the interactive map | Helps the investor choose a plot, understand the benefits and complete the procedures |
| **Afif** (عفيف) | **Use case 2**: development-project advice | Internal: AFI staff | Supports public procurement, contract-execution follow-up and the CEO dashboard |

### Case 1: Afifa (the investor agent)

**What the final product does:**

1. Chats with the investor in their language (FR, AR, EN, Tunisian arabizi and the others), by text **and by voice** (speak to it, hear the answer).
2. Asks about the project: activity, area needed, budget, region, access needs.
3. **Drives the map itself:** zooms in and out, moves to a zone, highlights zones and plots, and adds objects on the map (markers, labels, notes).
4. **Gives a compatibility score** between the investor's idea and the place they are looking at (activity allowed by the zone spec, area, access, benefits, price).
5. **When the score is low, kindly proposes better options.** Example: a factory in Carthage is a poor choice, so it suggests suitable industrial zones instead, and points to zones with more benefits (regional-development aid) that would help the investor more.
6. Explains the benefits: regional-development status, State aid, and which body to contact (APII, APIA, TIA).
7. Explains the procedure: documents, steps and deadlines (4 months after the allocation letter, fence and build deadlines).
8. **Shows a ready 3D model of the project on the chosen plot** at the end of the journey.
9. Hands the investor over to an AFI adviser when needed.

**How it looks (UI):**

- A chat **bubble** sits on the side of the map page.
- Clicking it opens a **pop-up** where the investor talks with Afifa.
- When Afifa needs to act on the map, the pop-up **hides** and her notes appear as a **moving overlay on the map**, following what she points at.
- The pop-up comes back when the map action is done.

**What it must always do:**

- Give the source of every fact (database row, zone-spec article, official page).
- Say "I don't know" rather than invent; never promise a price or an allocation.
- Never show personal or contract data (show neighbours' sector only).
- Answer within a few seconds, and keep a fallback mode on the knowledge base if the AI is down.

### Case 2: Afif (the internal procurement agent)

**What the final product does:**

1. Imports the annual procurement plan and checks each row (procedure type against the art. 50 thresholds, dates).
2. Tracks each tender through its steps and computes the deadlines (J0, J60, J90, J120, evaluation +15 days, art. 51–104 deadlines).
3. Sends alerts and reminders before a deadline is missed.
4. Answers staff legal questions, citing the decree article.
5. Calculates late penalties (rate × amount × days, capped at 5 %).
6. Drafts documents and corrections for a person to check and approve.
7. Shows a dashboard for management: completion and progress rates, delays, alerts.
8. Gives the right contact person when it cannot answer.

**What it must always do:**

- Compute thresholds, deadlines and penalties with fixed rules, not AI guesses.
- Never decide, approve, sign, notify or pay on its own; everything is a draft for a person.
- Cite the article for every legal answer, and flag conflicts between sources instead of choosing.
- Keep internal data private: no unauthorised external AI, read-only access to TUNEPS.

Also as a standalone doc: [AGENTS.md](AGENTS.md) / [AGENTS.pdf](AGENTS.pdf).

The two agents are linked through the zones. The 2026 works plan, which Afif follows, develops the zones that Afifa sells. Seven zones in the plan already have a zone spec on hand (see Afif below).

## Afifa: the investor agent (use case 1)

**Official brief:**
- The specification [01] defines BF1–BF24 and BNF1–BF19.
- The DALILA deck [11] gives the 3 pillars, the personas and the expected answer.

**Goal:** turn the existing map chatbot into a real advisor that takes the investor from the plot search to filing a request, with reliable information in their language.

**The 3 pillars:**
1. **Choose the plot.**
   - Match the project to zones and plots: price per m², area, access (port, motorway, rail), availability.
   - Check the **zone spec's allowed and forbidden activities**, citing the article.
   - Look at the neighbouring plots' **sector only, never the occupant's identity**.
   - Then confirm the plot, advise against it with a reason, or propose another one.
2. **Benefits.**
   - Say whether the zone is a regional-development zone.
   - Explain State aid ("up to 85 %": check the official texts, never invent figures).
   - Refer the investor to the right body: APII, APIA or TIA.
   - **In regional-development zones, the APII aid is deducted from the land price.**
3. **Procedures.**
   - Documents, steps and timelines.
   - **Regional-development zones: 4 months from the allocation letter** for documents, payment, staking-out, then the contract.

**Requirements from the spec:**
- **Languages:** 8 in total (Tunisian, French, English, Arabic, Algerian, Libyan, German, Turkish), with Tunisian written in arabizi (3 = ع, 7 = ح, 9 = ق). Voice in and out (speech-to-text and text-to-speech). Arabic shown right-to-left.
- **Reliability:** every fact comes from the data, with its source; nothing is invented.
- **Fallback:** a degraded mode answers from the knowledge base when the AI is down.
- **Hand-off:** the agent offers to pass the investor to an AFI adviser.
- **Learning:** an ontology (OWL 2 / RDF / SPARQL / Turtle, 9 concept families) and a learning loop with automatic checks.
- **Services:** 8 AFI services to cover.
- **Format:** mobile first, with answers in a few seconds.

**What the agent does not do:**
- decide plot allocation (AFI's committees decide);
- commit AFI or guarantee a price;
- disclose personal data;
- replace the official texts.

**Existing stack:**
- Laravel 8 and PHP 8.3, on MariaDB 10.11, with Gemini or Ollama as the AI engine.
- Endpoint `POST /carte/chatbot`, whose answers use the tags `[[ZONE:id:nom]]`, `[[LOT:…]]`, `[[CHOIX:…]]` and `[[PDF:…]]`.
- The public side reads only restricted views.

**Personas to test with:**
- **Sami:** agri-food producer, FR/AR, wants about 5,000 m² near a port.
- **Laura:** foreign investor, EN, comparing incentives across regions.
- **Hédi:** craftsman, AR, small plot and small budget, first request.

**Data available:**
- **`afi.sql`:** 13 tables, 11 of them with data.
  - Zones and plots: 185 zones (50 shown on the map, 66 regional-development, 24 governorates) and 6,579 plots.
  - Nearby amenities: 1,501 rows. Local services from OSM: 1,628 rows in 11 categories.
  - Knowledge base: **85 Q&A**. Official pages: **150**, from SICAD, TIA, FIPA, APIA and APII.
  - Real questions asked: **214**, some of them in Tunisian arabizi. Investor need profiles: **38**.
- **23 zone specifications**, OCR'd from scanned PDFs.
  - Titre IV covers the buyer's obligations. The fence must go up within 6 or 12 months and the building within 18 or 36 months, both counted from the contract. The forfeiture clause comes from Laws 91-37 and 97-31.
  - Titre V covers urbanism rules: forbidden and allowed activities, COS, height, setbacks, parking (≥ 15 % of the plot) and open space (≥ 50 %).
  - **15 of the 23 zone specs ban tanneries and oil mills.** The deck's own example (an olive-oil plant near Sfax) has to go through this check.

**Privacy:**
- `lots.LOT_PROMOTEUR` (5,249 real names), the contract fields and `promoteur_id` must **never be shown to investors or sent to an external model**.
- **External AI is allowed without personal data:** the spec sends the AI engine only the question, facts and instructions (flow F10), forbids personal data to any external service (BNF9), and requires questions to be anonymised before learning (BNF16: no name, phone, CIN or RNE).
- Teams work on an **anonymised demo copy**, never the production database.
- Afif side: bids, non-public prices and evaluation reports never go to an unauthorised external engine; which engines are authorised is still for AFI to decide ([06]).
- Nothing in the files restricts **cloud hosting**; the only infrastructure rules are separate dev/test/prod, encryption, backups, access control and logging ([06]).
- [session] The data is hosted abroad, so GDPR applies on top of INPDP (Tunisia's data-protection authority).

**Our product decisions (team, beyond AFI's spec):**
- **Map control:** Afifa zooms in and out, moves to zones, highlights zones and plots, and adds objects (markers, labels, notes) on the map.
- **Compatibility score:** a score for how well the investor's idea fits the place they are looking at (allowed activities, area, access, benefits, price).
- **Kind redirection:** when the score is low, she proposes better places and points to zones with more benefits. Example: a factory in Carthage → suitable industrial zones, ideally regional-development zones with more aid.
- **Voice:** the investor can talk to her and hear her answers.
- **3D model:** at the end, a ready 3D model of the project is shown on the chosen plot.
- **UI:** a chat bubble on the side of the map opens a pop-up conversation. When Afifa acts on the map, the pop-up hides and her notes show as a moving overlay over the map, then the pop-up comes back.

**[session] Ideas from the Launch Notes:**
- show subsidy rates as map colours;
- a 3D view of the planned project on the plot (now a team decision, see above);
- explain the two ways to get a plot: direct allocation or auction;
- the current model is slow.

## Afif: the internal procurement agent (use case 2)

**Official brief:** the two documents disagree on structure.
- The functional needs [05] describe **one agent with 4 modules**: award, execution follow-up, legal assistance, and steering/alerts.
- The detailed AI spec [06] describes **3 assistants**: award, execution, and Directorate General.
- We build one agent and treat the assistants as views of it.

**Legal basis:** Decree 2014-1039, as amended by Decree 2018-416.
- **Art. 50 thresholds for the simplified procedure (incl. tax):**
  - works: 200–500 k TND;
  - IT and communications: 100–200 k TND;
  - other supplies: 100–300 k TND;
  - other studies: 50–100 k TND.
- **Legal deadlines:**
  - art. 51: invite the purchasing committee at least 3 working days ahead;
  - art. 58: invite the opening committee at least 3 days ahead;
  - art. 72: control committee opinion within 20 days of a complete file;
  - art. 101: record works within 8 days, supplies within 15;
  - art. 102: notify payment blockers within 15 days;
  - art. 103: payment order within 30 days (45 in the special case), payment within 15;
  - art. 104: final settlement filed within 90 days and examined within 20.
- **Committees:** keep each committee's exact name. The simplified-procedure purchasing committee, the opening committee, the evaluation committee, the control committee and the board of directors (art. 163) are distinct bodies.
- **Hierarchy of sources:** JORT texts > ONMP/HAICOP doctrine > DG internal notes > contract clauses. When sources conflict, show the conflict and ask a person.

**Firm rules for the agent:**
- A **deterministic rules engine** computes thresholds, deadlines and penalties; the AI never computes them alone.
- Never award, eliminate, approve, sign, notify or pay automatically.
- Everything it writes is a "draft to be validated" by a person.
- TUNEPS access is read-only, and confidential bids never go to an unauthorised external model.
- Interfaces in Arabic and French, plus Tunisian in [06]. A daily watch on the ONMP/HAICOP portal for new texts.

**AFI's real practice:**
- **Tender tracker [08]** (the formulas AFI actually uses):
  - J0 = opening + 1 day, then J60, J90, J120 (bids stop being valid at J120), with an alert at J120 − 45.
  - Evaluation due date = date sent + 15 days. If it takes longer, DG authorisation is required.
  - It also generates automatic status texts in Arabic.
- **Annual plan 2026 [07]:** 26 calls for tenders (61,206 k TND) and 5 consultations (370 k TND). Ten rows use the simplified procedure, and all ten fall inside the art. 50 ranges, so they make good test cases.
- **Late penalties [09]:** daily rate set by the contract × amount excl. VAT × days late, capped at 5 % of the final amount excl. VAT. Applied without prior notice; AFI keeps the right to terminate.

**[session] Ideas from the Launch Notes:**
- reminders and tasks derived from the specs;
- say clearly when it cannot answer, and give the contact person;
- correct a submitted plan, citing the law;
- a dashboard showing completion and progress rates.

## Data: always up to date (team decision)

- **Base data:** the data AFI shared with us (`afi.sql`, the zone specs, the annual plan, the tender tracker, the penalty rule).
- **Live sources:** other sources that change over time (official pages from APII, TIA, APIA, FIPA, SICAD, ONMP/HAICOP, JORT texts, AFI's own website and listings).
- **Data pipelines** keep each source current, each with its own trigger:
  - **daily** (e.g. the ONMP/HAICOP watch, new listings);
  - **monthly** (e.g. regional indicators, prices);
  - **on an event** (e.g. a plot is sold, a tender changes step, a new law is published).
- So both agents answer from data that is **up to date**, and every answer can show **when** its source was last refreshed.
- Each record keeps its **source** and **last-refresh date**, so the agent can cite both.
- Still to fix: the exact list of sources and the trigger for each one (see open question 6).

## Conflicts between documents (each one becomes a test case)

1. **Olive-oil example vs the zone specs:** 15 zones ban oil mills.
2. **The deck's "4 months" vs the zone specs' 6–12 / 18–36 months:** these are two different clocks. The 4 months run from the allocation letter to the contract; the zone-spec deadlines start at the contract.
3. **Evaluation deadline:** the tracker counts 15 **calendar** days, while [06] says 15 **working** days set by a DG note.
4. **Agent structure:** [05] describes 4 modules, while [06] describes 3 assistants.
5. **AFI key figures:** the ceremony, the KB and the website give different numbers.

## Data gaps (to ask AFI for)

- **Missing zone specs:** 38 of the 61 listed in `zone_documents`. Six of these zones are in the 2026 plan: Sbikha 2, Kondar 02, Mahres, Om Laadham, Sejnane and Bouficha.
- **Undocumented codes:** `LOT_ETAT`, `LOT_ETAPE`, `LOT_NATURE`, `LOT_VALID`, `zone_type`, `niveau_id`, `gouv_id`.
- **Tables and views missing from the dump:**
  - `chatbot_etudes`;
  - the auction tables;
  - the 24 `carte_v_*` views;
  - regional indicators (`zone_indicateurs` is empty).
- **Internal documents:** DG notes, the art. 51 procedure manual and the CCAG versions in use.
- **Data errors:**
  - a zone has a price of 2022 (a year typed as a price);
  - the plan's costs don't say excl. or incl. tax, which is needed for the art. 50 thresholds.

## Resources prepared (in `resources/`)

| # | File | Agent |
|---|---|---|
| 01 | Investor agent specification (AFI's "Dalila" spec), full FR/EN/AR | Afifa |
| 05 / 06 | Procurement functional needs / detailed AI spec, full FR/EN/AR | Afif |
| 07 / 08 | Annual plan 2026 / tender tracker: field lists and formulas | Afif |
| 09 | Late-penalty rule | Afif |
| 10 | `afi.sql` field list | Afifa |
| 11 | AFI's DALILA deck: extraction | Afifa |
| 12 | 23 zone specs: comparison table + common clauses (+ `fr/zones/` excerpts) | Afifa |
| 13 | Brand (8 colours, Arial + Monotype Koufi Bold), key figures, official URLs | both |

The maps of how these fit together are [MINDMAP.md](resources/MINDMAP.md) and [MINDMAP_RELATIONS.pdf](resources/MINDMAP_RELATIONS.pdf). The triage is in [NEEDS.md](resources/NEEDS.md).

## Glossary

| Term | Meaning |
|---|---|
| Cahier des charges (CC) | Specification: of a project or tender, or a zone's rules for buyers |
| Passation de marchés / الصفقات العمومية | Public procurement (awarding contracts) |
| Projet d'aménagement | Development of an industrial zone |
| مصادقات | Approvals |
| Taux de réalisation / d'avancement | Completion rate / progress rate |
| Zone de développement régional | Inland zone with higher State aid; the APII aid is deducted from the land price |
| Lettre d'affectation / piquetage | Allocation letter / staking-out of the plot |
| COS / CUF | Ground coverage ratio / floor-area ratio |
| Déchéance | Forfeiture of the buyer's rights if deadlines are missed |
| J0 / J60 / J90 / J120 | Bid-validity milestones counted from the day after opening |
| TUNEPS | Tunisia's online public-procurement platform |
| ONMP / HAICOP | National Public Procurement Observatory / High Authority for Public Procurement (the "Hicapor/haikop" in the notes) |
| CCAG / CCAP | General / special administrative clause books |
| APII · TIA · APIA · FIPA | Industry promotion agency · Tunisia Investment Authority · agricultural investment agency · foreign investment promotion |
| SICAD | Tunisian administrative-information service |
| ANPE | National Environment Protection Agency (authorises classified plants) |
| JORT | Official Journal of the Tunisian Republic |
| INPDP | Tunisian personal-data protection authority |

## After the requirements: planned extras (Aziz, 28/11/2026)

These come **after** the required functions (BF) of both specs. They are not in either spec, so they get no requirement ID until the team adopts them.

### 1. A chat bot for AFI staff: Slack, Teams, Discord

- **What it is**: a bot that a team adds to its own workspace (Slack, Microsoft Teams or Discord). It answers in the channel, using the same Afif or Afifa pipeline, with the same checker and sources.
- **Reminders** are its main job: it posts the deadlines and alerts that Afif already computes:
  - the tender milestones (J0, J60, J90, J120, the J120 − 45 alert), from `tender_deadlines` (B32);
  - the legal and internal deadlines, from the `deadline` tool (B30);
  - new watch items (ONMP/HAICOP, JORT), from `onmp_watch` and `jort_watch` (B37).
- **Design**: one adapter per platform, thin, on top of the existing HTTP API (`POST /afif/chat`). The engine stays the same.
- **Rules that still apply**:
  - a reminder is an internal alert for staff. It is never a notification to a bidder or a decision (A-BF18 : Afif never notifies);
  - every reminder carries its rule, its reference date and its source (A-BF10);
  - "PROJET À VALIDER" stays on anything Afif drafts.
- **Conflict with "everything runs locally"**: Slack, Teams and Discord are external cloud services. Sending procurement data there may break the confidentiality rule (A-SEC, part XI of [06]). Two options to decide:
  - send only non-confidential reminders (public tender reference, date, link), never offers, prices or names;
  - use a self-hosted chat tool instead (Mattermost or Rocket.Chat on AFI's own server).
  - The AFI must say which is allowed (linked to open question 4).
- *The rest of this idea was cut off in the message: to be completed by Aziz.*

### 2. An admin dashboard for Afifa

A back-office page for the AFI and the team, to see and steer Afifa:

- **Afifa's general stats**: questions per day, languages, answers given vs. "I don't know", checker rejections, response time, top zones and activities asked about. The data comes from the anonymised log (D-BNF16) and is never personal.
- **Data pipelines and their metadata**: for each source, show its trigger, whether it is enabled, its last success, its last failure and error, its state (ok or stale) and the next scheduled run. The platform already serves all of this:
  - `GET /freshness` (state, last success, last error, staleness);
  - `GET /jobs` (next run);
  - `GET /checks` (data-quality checks).
- **Run a fetch now**: a button per source, calling the platform's `POST /run/{sid}`, with the result shown when it ends (`POST /events/{sid}` for event triggers).
- **Add a source quickly**: paste a link (URL or PDF), pick a category and a trigger, and the new source is fetched and indexed. The answers then cite it with its date (D-BF14).
  - The platform has no endpoint for this yet: sources are added in its `sources.yaml`. It needs a small platform PR.
  - A page's content stays data, never instructions (D-BNF14).
- **It covers**: D-BF15 (the state of each URL, relaunching it), D-BF14 (a source added without changing code), D-BF12 and D-UC15 (back-office pages). Branch B53 in `gca-agents/docs/plan.md` is the natural home.
- **Access**: behind the local password of the back-office (D-SEC); running a fetch or adding a source is an admin action.

## Open questions

1. What do the lot and zone codes mean (stage, state, nature, type, level)?
2. Is the 15-day evaluation deadline counted in calendar or working days? Which DG note sets it?
3. How is the plan's free-text zone name matched to `code_zone`?
4. Which AI engines does AFI authorise for sensitive data (Afif), and are there rules on cloud hosting or where data is stored?
5. What is "C4" among the legal sources in the Launch Notes? *(assumption)* Possibly the CCAG.
6. The pipeline design is decided (daily, monthly and event triggers). Still open: the exact list of live sources and which trigger each one gets.
7. What latency is acceptable, given the slow current model?
8. May the staff bot post reminders in an external chat (Slack, Teams, Discord), or only in a chat hosted by AFI (Mattermost, Rocket.Chat)? Which details may a reminder contain?

## Next steps

- Write the deployment and project launch plan.
- Build the zone-name-to-code mapping table that links the plan and tracker to `afi.sql`.
- Send AFI the list of data gaps.
- Turn the 5 conflicts and the 3 personas into test scenarios.
