---
language: en (full translation of the French source)
document: Specification — AGENTIC Hackathon: AFI AI Agent (Dalila)
source: "Hackathon Agentic/Cahier des charges — Hackathon AGENTIC Agent IA AFI (Dalila) (2).docx"
---

> **English version — complete, section-by-section translation of the French source. Nothing is summarised.** The 6 figures are transcribed as text where they appear. Code names (tables, classes, routes, tags) are kept exactly as in the source.

### I. General context

> **Agent name:** AFI calls this agent "Dalila" in its official documents (faithful text below). Our team calls it **Afifa** (use case 1); the internal agent (use case 2) is **Afif**.

The overall purpose of the project is to evolve Dalila, the assistant of the Agence Foncière Industrielle (AFI — Industrial Land Agency), into an AI Agent that understands and speaks Tunisian and the other languages of its visitors, both in writing and by voice.

### II. Project presentation

The purpose of the project is to set up an AI Agent serving investors, developers (promoteurs) and AFI staff.

The objectives of the project are therefore to:

- Guide the investor to the AFI service they need;
- Understand an investor who writes or speaks in Tunisian, French, English, Standard Arabic, Algerian, Libyan, German or Turkish;
- Answer in the investor's language without losing the precision of the figures;
- Add voice: listen to a question and read the answer aloud, with a Tunisian voice for Tunisian;
- Move from a chatbot to an agent that chains real actions: find a plot, compare, prepare an application file;
- Learn automatically from investors' questions, based on an ontology and semantic analysis, without any intervention by an AFI agent;
- Invent nothing: every figure, price or availability comes from AFI data.

Setting up the agent will make it possible to:

- Open Dalila to visitors who are not comfortable in French or in writing;
- Replace keyword search with an understanding of the meaning of the question;
- Reduce manual entry of knowledge, thanks to automatic learning;
- Add an information source simply by adding a URL in the configuration;
- Give AFI a clear view of the needs expressed and of unanswered questions.

### III. Context, organisation and actors

#### 1. Context

The agent links visitors, AFI data, official sources, and the AI and voice engines.

> **Figure 1 — The agent connects visitors and AFI to data, sources and engines** (transcription of the diagram)
> - Centre: **AI Agent Dalila** — understands, decides, answers and learns.
> - **Visitor**: writes or speaks in one of the 8 languages (two-way exchange with the agent).
> - **Logged-in developer (promoteur)**: tracks their requests, resumes their project.
> - **AFI agent (staff)**: supervises learning, follows up needs.
> - **Administrator**: configures engines, languages and access rights.
> - **AFI data**: zones, plots, prices, `carte_v_*` views.
> - **Official sources**: AFI, INS, TIA, SICAD, FIPA, APII, APIA, ministries.
> - **AI and voice engines**: Gemini, Ollama, voice APIs.

#### 2. Organisation and actors

##### (i) Presentation of the question-handling process

| Heading | Content |
|---|---|
| Purpose | Answer investors' questions and direct them to a zone, a plot or a procedure |
| Scope | Any question asked to Dalila on the public map, written or spoken, in the 8 languages |
| Process owner | AFI |
| Human resources | AFI agents (learning supervision, needs follow-up), administrator |
| Material resources | Laravel application of the public map, MariaDB database, AI engines, voice APIs, official sources |
| Process objective | Give an exact answer, drawn from AFI data, in the visitor's language |
| Start | Receipt of a written or dictated question |
| End | Answer delivered to the visitor, then automatic learning if needed |

##### (ii) Process diagram

> **Figure 2 — Every question follows the same path, and the agent learns on its own after checks** (transcription of the swim-lane diagram: Visitor / AI Agent / Data and sources / AFI agent)
> 1. **Question** (Visitor) — written or dictated → 2. **Transcription** (AI Agent) — if spoken → 3. **Understanding** — language, meaning, ontology → 4. **Decision** (diamond).
> - "Facts" branch: 4 → 5. **Search** (Data and sources) — plots, prices, sources → 6.
> - "No search" branch: 4 → 6. **Drafting** — visitor's language → 7. **Answer** — text, buttons, voice → 8. **Feedback** (Visitor) — useful or not useful.
> - "Feedback" branch: 8 → 9. **Preparation** — synonyms, knowledge → 10. **Check** — source, figures, tests → 11. **Supervision** (AFI agent) — log, cancellation; plus a return arrow "enriches the ontology" back to step 3.
> - Legend: coloured = to be built or extended (steps 2, 3, 4, 6, 9, 10, 11).

##### (iii) Process description

| No. | Step | Actor | Description | Means |
|---|---|---|---|---|
| 1 | Question submission | Visitor or developer | Writes a message or dictates the question | Dalila window |
| 2 | Transcription | AI Agent | Turns voice into text and displays it | Speech recognition (to be built) |
| 3 | Understanding | AI Agent | Detects the language, makes arabizi readable, links the question to ontology concepts | Semantic module (to be built) |
| 4 | Decision | AI Agent | Decides whether to ask a multiple-choice question, search for a zone or plot, consult knowledge or sources, or redirect to AFI | Tool-using agent (to be built) |
| 5 | Fact retrieval | Existing modules | Computes plots, prices and proximities, and reads knowledge and sources | Dalila modules, `carte_v_*` views |
| 6 | Drafting | AI Agent | Writes in the visitor's language without changing figures or links | AI engine |
| 7 | Answer | AI Agent | Sends the text and buttons, and reads the answer aloud if voice is on | Dalila window, speech synthesis |
| 8 | Feedback | Visitor or developer | Rates the answer useful or not useful | Dalila window |
| 9 | Preparation | AI Agent | Spots misunderstood, frequent or poorly rated questions, then prepares synonyms and knowledge | Learning module (to be built) |
| 10 | Check and publication | AI Agent | Verifies the source, the figures and the test set, then publishes or rejects, without human intervention | Learning module (to be built) |
| 11 | Supervision | AFI agent | Reviews the log and cancels an addition if needed, after the fact; no action is required to publish | Back-office "Map settings" (Paramètres carte) |

### IV. Functional scope

The agent must handle the conversation in the 8 languages, the exchanges with data and engines, and the learning loop.

#### 1) List of flows to handle

| Domain | Flow | Description | Activity |
|---|---|---|---|
| Conversation | F01 – Visitor question | Text of at most 500 characters, or voice | Received by the agent |
| Conversation | F02 – Transcribed question | Text produced by speech recognition | Received by the agent |
| Conversation | F03 – Visitor context | Page, zone and plot displayed, favourites; requests and memory if the developer is logged in | Received by the agent |
| Conversation | F04 – Answer | Text, clickable zones and choice buttons, in the visitor's language | Sent by the agent |
| Conversation | F05 – Spoken answer | Reading of the answer | Sent by the agent |
| Conversation | F06 – Feedback | Useful or not useful, with optional comment | Received by the agent |
| Data | F07 – Search on AFI data | Requested zones, plots, prices and proximities | Sent by the agent |
| Data | F08 – Search result | Facts computed in the database | Received by the agent |
| Data | F09 – Source extract | Text read from a URL in the configuration, with its link | Received by the agent |
| Engines | F10 – Request to the AI engine | Question, facts and instructions, without personal data | Sent by the agent |
| Engines | F11 – AI engine draft | Text to be checked before sending to the visitor | Received by the agent |
| Learning | F12 – Candidate addition | Synonym, concept or knowledge to be checked | Sent to automatic check |
| Learning | F13 – Check result | Publication or rejection, recorded in the log | Received by the agent |
| Data | F14 – Service sheet | Conditions, documents, fees, place of submission and link for the requested service | Received by the agent |

#### 2) Conversation flow data: `POST /carte/chatbot`

| Direction | Field | Content |
|---|---|---|
| Input | message | Visitor's text, 500 characters max |
| Input | history | 20 messages max, role and content |
| Input | lang | fr, en or ar today; tn, dz, ly, de and tr to be added |
| Input | context | Page, zone and plot displayed, favourites |
| Output | message | Answer, with the tags `[[ZONE:id:name]]`, `[[LOT:id:name]]`, `[[CHOIX:text]]`, `[[PDF:url:label]]` |
| Output | log_id, source, action | Log entry, origin of the answer, opening of a zone |

#### 3) Languages to cover

| Language | Code for `lang` | Voice (regional code) | Script and points of attention |
|---|---|---|---|
| Tunisian | tn (to create) | ar-TN | Arabic letters or arabizi, often mixed with French; **priority language** |
| French | fr (exists) | fr-FR | Zone names kept as they are |
| English | en (exists) | en-US | Zone names kept as they are |
| Standard Arabic | ar (exists) | ar-SA today | Right-to-left |
| Algerian | dz (to create) | ar-DZ | Arabic or Latin letters, mixed with French; must not be confused with Tunisian |
| Libyan | ly (to create) | ar-LY | Arabic or Latin letters; must not be confused with Tunisian |
| German | de (to create) | de-DE | Left-to-right |
| Turkish | tr (to create) | tr-TR | Left-to-right, characters ç, ğ, ı, ş |

#### 4) Functional requirements

Functional requirements state what Dalila must do; those marked "Mandatory" form the baseline expected from every team.

| Ref. | Requirement | Priority | How to verify |
|---|---|---|---|
| BF1 | Detect the message language among the 8 languages, and distinguish Tunisian, Algerian, Libyan and Standard Arabic | Mandatory | « n7eb terrain f Sfax » is recognised as Tunisian |
| BF2 | Understand Tunisian, even mixed with French and with no fixed spelling | Mandatory | « 3andi projet sardine » and « عندي مشروع سردين » give the same result |
| BF3 | Answer in the visitor's language and script | Mandatory | Question in arabizi → answer in arabizi |
| BF4 | Make existing functions accessible in the 8 languages: land search, proximity, project qualification, procedure, project study | Mandatory | Each function is triggered from a question in each language |
| BF5 | Keep clickable zones and choice buttons in answers in every language | Mandatory | Links and buttons work after rephrasing |
| BF6 | Say clearly when information is missing, and redirect to AFI | Mandatory | Question outside the data: nothing invented, AFI contact given |
| BF7 | Ask a question by voice in the 8 languages, with display of the recognised text | Mandatory | A dictated question gets the right zone |
| BF8 | Read the answer aloud in the visitor's language; for a dialect without a suitable voice, in Arabic, and say so | Mandatory | Figures and zone names pronounced correctly |
| BF9 | Turn the microphone and voice reading on or off at any time | Mandatory | Visible button, choice respected |
| BF10 | Chain several actions for one request (tool-using agent) | Desired | « 3000 m² plot near a port, cheapest possible » combines search and comparison |
| BF11 | Prepare an acquisition request from the conversation, without submitting it without confirmation | Desired | Pre-filled form, confirmed by the developer |
| BF12 | List for AFI the dialect questions that were misunderstood | Desired | Usable list to enrich the knowledge base |
| BF13 | Continuous voice conversation, without pressing a button each turn | Desired | Three turns chained by voice |
| BF14 | Read information from URLs given in the configuration and use it to answer, in the visitor's language and with the source link | Mandatory | A URL added in the configuration feeds an answer after reading, without code changes; on zones, plots and prices, AFI data keep priority |
| BF15 | Give the AFI agent the status of each URL: last read, failure, re-read; also read PDF documents | Desired | A broken URL is visible and re-reading it works |
| BF16 | Build a domain ontology in OWL/RDF, stored in a knowledge graph: concepts, relations and synonyms in the 8 languages | Mandatory | The 9 concept families of section IV.5 are present and linked to AFI data |
| BF17 | Understand a question by its meaning: link it to ontology concepts and search by semantic similarity, not only by keywords | Mandatory | « terrain », « plot », « أرض » and « 9at3a » lead to the same concept; a rephrased question finds the same knowledge |
| BF18 | Learn from questions: spot misunderstood, frequent or poorly rated questions, then learn new synonyms, concepts and knowledge | Mandatory | A question first misunderstood is handled correctly once the learning is published |
| BF19 | Automatically check what is learned, then publish it without intervention by an AFI agent | Mandatory | An addition without a verifiable source, that makes the ontology inconsistent, or that degrades the test set is rejected and logged |
| BF20 | Reason over graph relations, with an OWL reasoner or SPARQL queries, to advise — e.g. link a sector to its agencies and to useful amenities | Desired | A fishing project is directed to APIA and to zones near a port, with an explanation of the link |
| BF21 | Allow the AFI agent to view the log of what has been learned and to cancel an addition after the fact | Mandatory | A cancelled addition is no longer used in subsequent answers |
| BF22 | Guide the investor to the AFI service they need, through multiple-choice questions, even if they do not know the service's name | Mandatory | « The bank is asking me for a paper for my loan » leads, after one question, to the mortgage-registration certificate, in each of the 8 languages |
| BF23 | Give, for each service, the conditions, required documents, fees, place of submission and link to the source | Mandatory | The 8 services in section IV.6 are covered; announced fees are those of the source, never an estimate |
| BF24 | Redirect to the AFI contact when the requested service is not covered, without inventing a procedure | Mandatory | An off-list request gets the AFI contact, and the question is added to the needs analysis |

#### 5) Ontology and learning

The ontology starts from the data already present in the application; it is written in OWL/RDF and stored in a knowledge graph queried in SPARQL. Prices, statuses and availabilities remain read from the AFI database: the graph only keeps the link to the plot.

| Concept family | Examples | Starting point in the existing system |
|---|---|---|
| Place | Governorate, industrial zone | 24 governorates, 50 visible zones |
| Plot (lot) | Area, status, price | Views `carte_v_lots`, `carte_v_zones` |
| Business sector | Agri-food, textile, fishing | 437 activities `par_activite_nat`, `ChatbotBesoins::SECTEURS` |
| Amenity and proximity | Electricity, gas, port, railway station | 15 amenities, `zone_services` |
| Procedure | Acquisition, auction, required documents | Knowledge base, SICAD sheets |
| Incentive | Regional development subsidy | Zone data, official sources |
| Agency | AFI, INS, TIA, APII, APIA, FIPA | Sources in the configuration |
| Project | Nature, jobs, investment | `QualificationProjet`, `ConseilProjet::NATURES` |
| AFI service | Release of mortgage (mainlevée), land-status certificate, certified copy | Knowledge base, AFI services page |

> **Figure 3 — Dalila learns from questions on her own, after automatic checks** (transcription)
> **Question** (written or dictated, in one of the 8 languages) → **Semantic analysis** (concepts and intent linked to the ontology) → **Dalila's answer** (from AFI data and sources) → *misunderstood questions, negative feedback* → **Candidate additions** (synonyms, knowledge, frequent questions) → **Automatic check** (source, figures, tests, then publication or rejection) → **Enriched ontology** (OWL/RDF graph and knowledge base, versioned) → *improves the next answer* → back to Semantic analysis.
> Legend: coloured = to be built (Semantic analysis, Candidate additions, Automatic check, Enriched ontology).

Dalila learns on her own from questions, without waiting for an AFI agent: automatic checks replace validation, because otherwise a learned error would be repeated to every investor.

Note: the agent must remain extensible, so that a language, a source or a tool can be added without rewriting the rest.

#### 6) AFI services to cover

The agent guides the investor to the service they need. This list starts from the current knowledge base; teams complete it with AFI's official services page.

| Service | Investor's need | Existing knowledge sheets |
|---|---|---|
| Acquisition of a plot | Buy an industrial plot | 12 to 17 |
| Auction sale | Take part in a public sale | 24 and 25 |
| Land-status certificate (attestation de situation foncière) | Know the status of a plot | 18 |
| Mortgage-registration certificate (attestation d'insertion d'hypothèque) | Obtain a bank loan | 19 |
| Release-of-mortgage certificate (attestation de mainlevée) | Obtain the release on one's land | 23 |
| Deed of clarification or final contract (acte de précision / contrat final) | Separate the plot as distinct property | 20 |
| Sale authorisation | Sale of a plot by a leasing company | 21 |
| Certified copy | Obtain a copy of the contract or deed | 22 |

The services page answered with a CAPTCHA during an automated read from the application server. If it cannot be read, the agent answers from the knowledge base and the failure appears in the URL status (BF15).

### V. Overall description of use cases

The diagram defines the agent's context and its main functions, split among four categories of actors.

> **Figure 4 — Use-case diagram "System: AFI AI Agent – Dalila"** (transcription)
> - **Visitor**: Ask a question; Talk to Dalila; Listen to the answer; Get guided answers; Choose a zone or a plot; Discover a project; Download a study; Give feedback; Find an AFI service. All «include» → **Examine the need**.
> - **Logged-in developer** (inherits from Visitor): Track their request with an identifier; Prepare a request. «include» → **Examine the need**.
> - **Examine the need** → **Analyse the needs expressed** → **Produce an intelligent recommendation** → **Automatically run the steering tool** («extend»; note: *automatic update of the tooling from the needs expressed through the solution*).
> - **AFI agent**: Supervise learning; Consult the needs expressed; Follow the improvement of the ontology; Manage sources → **Monitor and control the learning process** (linked to "Analyse the needs expressed" and "Produce an intelligent recommendation").
> - **Administrator**: Configure the agent.

The visitor can ask questions, listen to answers, search for a zone or a plot, prepare a project study, look up the procedures of an AFI service, and give feedback.

The logged-in developer can do the same, and can also track their requests, resume their project and prepare an acquisition request.

The AFI agent supervises what is learned, manages knowledge and sources, and consults the needs expressed.

The administrator configures the engines, languages and access rights.

#### 1. Use case "Ask a question"

The visitor writes in one of the 8 languages, in Arabic letters, arabizi or Latin letters. The agent detects the language and answers in the same one.

#### 2. Use case "Talk to Dalila"

The visitor turns on the microphone and dictates the question. The recognised text is displayed before processing.

#### 3. Use case "Listen to the answer"

The visitor turns voice reading on or off at any time. The answer always remains available as text.

#### 4. Use case "Answer guided questions"

Faced with a broad request, the agent asks one question at a time with choice buttons. The visitor clicks, or types the answer.

#### 5. Use case "Search for a zone or a plot"

The visitor gives a place, an area, a budget or a proximity. The agent proposes suitable zones and plots, clickable on the map.

#### 6. Use case "Describe one's project"

The visitor describes the project. The agent asks for the region, jobs, investment and area, then gives a guide: agencies, procedures, incentives, zones.

#### 7. Use case "Prepare a project study"

The agent conducts a 10-question interview and delivers the study as a PDF.

#### 8. Use case "Give feedback"

The visitor rates an answer useful or not useful, with an optional comment. Negative feedback feeds learning.

#### 9. Use case "Ask a question to obtain an AFI service"

The visitor describes the need, even without knowing the name of the service. The agent asks one or two multiple-choice questions, identifies the service, then gives the conditions, documents, fees, place of submission and link. If the service is not covered, it redirects to the AFI contact.

#### 10. Use case "Track one's requests and resume one's project"

The logged-in developer asks about the status of their file. The agent relies on their requests, favourites and previous conversations.

#### 11. Use case "Prepare an acquisition request"

The agent pre-fills the form from the conversation. The developer checks and confirms the submission personally.

#### 12. Use case "Supervise learning"

Learning happens without the AFI agent. The AFI agent can view the log of what was learned or rejected, and cancel an addition after the fact.

#### 13. Use case "Manage knowledge and the ontology"

The AFI agent adds, edits or deactivates a piece of knowledge, a concept or a synonym, and can roll back to a previous version.

#### 14. Use case "Manage sources"

The AFI agent adds or removes a URL, re-triggers its reading and sees failures.

#### 15. Use case "Consult needs"

The AFI agent consults analysed conversations: profile, intent, project stage, sentiment, unanswered questions.

#### 16. Use case "Configure the agent"

The administrator chooses the AI and voice engines, active languages and access rights, without modifying the code.

### VI. Description of technical constraints

#### 1. Technologies

- The existing application runs on Laravel 8, PHP 8.3 and MariaDB 10.11.
- The current AI engine is Gemini; Ollama is used as a local model.
- A separate service, in Python for example, is accepted if it exposes an HTTP API.
- The interface must work on recent browsers, on desktop, tablet and phone.
- The browser microphone requires an HTTPS connection.
- Documentation is written in French.
- The ontology is written in OWL/RDF.

#### 2. Maintainability and robustness of the code

Development must follow a framework of security, modularity and scalability. The code is commented, settings live in the configuration, and an API outage must never block a text answer.

#### 3. Modularity

The agent's software architecture must be modular:

- **Communication module**: receives questions and sends answers, links and buttons.
- **Language module**: detects the language, handles arabizi and language mixing, drafts the answer.
- **Voice module**: turns voice into text and text into voice.
- **Semantic module**: links the question to ontology concepts, queries the graph in SPARQL and searches by meaning.
- **Processing module**: reuses land search, proximity, qualification and project study.
- **Sources module**: reads the configured URLs and keeps extracts with their link.
- **Learning module**: spots questions to process, checks additions and publishes them to the graph.
- **Administration module**: manages supervision, knowledge, sources, engines and rights.

Teams add dialect and voice around Dalila, without rewriting her search modules or her data rules.

> **Figure 5 — Dialect and voice plug in around Dalila** (transcription)
> - Inputs: **Dictated question** (browser or app microphone) → **Speech recognition** (8 languages, mixed words; API or model of choice) → **Language detection** (dialects and arabizi made readable for Dalila). **Written message** (Arabic letters, arabizi or Latin letters) → **Language detection**.
> - **OWL/RDF ontology** (knowledge graph queried in SPARQL) ↔ existing Dalila.
> - **Existing Dalila: `POST /carte/chatbot`** — land and proximity search, qualification, knowledge base, official sources; Gemini or Ollama engine, with a fallback answer without AI. **Figures, prices and availabilities remain drawn from AFI data.**
> - Outputs: **Answer in the language** (rephrases without changing figures or links) → **Speech synthesis** (voice of the language, otherwise announced fallback) → **Answer to the visitor** (text, choice buttons and voice reading).
> - Legend: coloured = to be built during the hackathon (speech recognition, language detection, ontology, answer in the language, speech synthesis).

The message is first brought to a form that Dalila understands; the computed answer is then rephrased in the visitor's language, then read aloud.

#### 4. Security

Security is taken into account from the start of the project, against the usual threats: authentication, access control, code injection and data leaks. On top of that comes an AI-specific risk: a web page or a question must never be able to change the agent's instructions.

#### 5. Quality: non-functional requirements

Non-functional requirements state how Dalila must behave; the targets below are the ones to measure and report.

| Ref. | Domain | Requirement | Target |
|---|---|---|---|
| BNF1 | Accuracy | Every figure, price or availability comes from AFI data; rephrasing does not change them | 100 % on the test set |
| BNF2 | Performance | Response time in text | 35 s at most, Dalila's current budget |
| BNF3 | Performance | Speech recognition, from end of sentence to text | 4 s at most |
| BNF4 | Reliability | If a dialect or voice API fails, Dalila still answers in text | No raw error message |
| BNF5 | Compatibility | French, English and Arabic keep working | No regression on the test set |
| BNF6 | Ergonomics | Usable on desktop, tablet and phone, with right-to-left display in Arabic | Demonstrated on all 3 formats |
| BNF7 | Accessibility | Every spoken answer also exists as text | On all answers |
| BNF8 | Privacy | Consent before using the microphone; audio not kept by default | Visible in the demo |
| BNF9 | Security | API keys outside the code, microphone over HTTPS, no personal data sent to an external service | No key in the repository |
| BNF10 | Maintainability | Dialect and voice engines interchangeable by configuration | Change without modifying the code |
| BNF11 | Portability | Works with the Laravel 8 application; a separate Python service is accepted if it exposes an HTTP API | Documented start-up |
| BNF12 | Licences and cost | Licence and cost of each API or model known and declared | Complete list in the deliverables |
| BNF13 | Consistency | The same question gives the same zones and the same figures in the 8 languages | 100 % on the test set |
| BNF14 | Web sources | Only configured URLs are read; page text is treated as data, never as an instruction; if reading fails, the last version keeps being used | A booby-trapped page does not change Dalila's behaviour; reading at least weekly |
| BNF15 | Controlled learning | Each addition keeps its origin, date and check result; ontology and knowledge are versioned | Rollback to the previous version possible |
| BNF16 | Learning privacy | Questions are anonymised before being analysed or learned | No name, phone number, CIN (national ID) or RNE (company registry no.) in what is learned |
| BNF17 | Learning measurement | The gain is measured on the same test set, before and after learning, in each language | Rate of understood questions goes up, with no drop in accuracy |
| BNF18 | Safety of automatic learning | The agent learns on its own synonyms, phrasings and answers backed by AFI data or a configured source; it never learns a price, availability or condition coming from a visitor; an addition requires several distinct conversations | No addition without a source; an influence attempt by a single visitor is rejected |
| BNF19 | Ontology standards | Ontology in OWL 2, facts in RDF, graph queried in SPARQL 1.1; synonyms written as labels with a language tag; export in Turtle format | The Turtle export loads without error; the OWL reasoner reports no inconsistency; a test SPARQL query answers for each concept family |

#### 6. Data and confidentiality

Teams work on an anonymised demonstration copy, never on the production database.

| Provided | Content | Condition |
|---|---|---|
| Dalila's code | Controllers, modules, views, routes of the public map | Use limited to the hackathon, unless AFI agrees otherwise |
| Zones and plots | Areas, prices, availabilities, amenities | Public map data |
| Knowledge base | Answers validated by AFI | With proof-reading control |
| Official sources | Extracts from TIA, SICAD, FIPA, APII, APIA; AFI, INS and ministries cited without automatic reading | Cite the source in answers |
| Test questions | Questions in the 8 languages, in arabizi and by voice | Provided by the jury on the day |

#### 7. Deliverables

Each team delivers a working demonstration, together with what is needed to take it over:

- Code repository with an installation file, with no key and no personal data.
- Live demonstration: text and voice in the 8 languages, arabizi included.
- Measurement table: speech-recognition errors, response times, accuracy of figures on the test set.
- List of APIs and models used, with licence and estimated cost.
- One-page note: known limitations and remaining work before going to production.

### Appendix: Description of the existing application

#### I. Dalila application

Dalila answers in French, English and Standard Arabic, but neither in Tunisian dialect nor with a good-quality voice. She runs in a Laravel 8 application (PHP, MariaDB), with Gemini as the main engine and Ollama as a local model.

| Function | What exists | Where in the code |
|---|---|---|
| Guided conversation | Questions one by one with choice buttons `[[CHOIX:…]]` | `ChatService`, partial `chatbot.blade.php` |
| Project qualification | Region, jobs, investment, area, then project guide | `QualificationProjet`, `ConseilProjet` |
| Land search | Plot or group of plots by area and location, computed in the database | `RechercheTerrain` |
| Proximity search | Zone near a railway station, a port, an airport | `RechercheProximite` |
| Knowledge base | 85 answers validated by AFI, managed in the back-office | `ChatbotConnaissances` |
| Official sources | 150 extracts read every week from the URLs in "Map settings" (TIA, SICAD, FIPA, APII, APIA); the AFI, INS and ministry websites, protected by CAPTCHA, are only cited with their role and link | `ChatbotSources` |
| Guided project study | 10-question interview, then study as PDF | `EtudeProjetGuidee`, `EtudeProjet` |
| Needs report | Analysis of zones and costs, as PDF | `RapportBesoin` |
| Conversation analysis | Profile, intent, stage, sentiment, unanswered questions | `AnalyseConversation` |
| Developer memory | Summary of previous conversations passed to the model | `AnalyseConversation::memoire` |
| Operation without AI | Answer from the knowledge base or AFI contact | `ChatbotController::reponseDeSecours` |
| Voice | Browser API only: dictation and reading in fr-FR, en-US, ar-SA | Web Speech API, page side |

**Observed limitations**

- **Dialect**: no handling of Tunisian or arabizi (« n7eb », « 3andi »). Only spelling mistakes in place names are corrected.
- **Voice**: no Tunisian voice or recognition. Dictation requires HTTPS and depends on the browser.
- **Accuracy**: the model sometimes adds claims absent from the data, for example about the subsidy.
- **Understanding**: search compares keywords, not meaning; there is no ontology.
- **Learning**: conversations are analysed, but Dalila learns nothing on her own; an agent adds every piece of knowledge by hand.

> **Figure 6 — Screenshot of the current Dalila screen** (transcription)
> Header: "Dalila · AFI Assistant — Online · Answers instantly", mute button, close button. Messages: "…That is an excellent strategy to optimise your investment." / "Zones benefiting from regional development subsidies indeed offer very advantageous conditions to support your project." / "So that I can direct you to the most suitable sites, which business sector are you targeting for your project?". Choice buttons: *Agri-food industry*, *Manufacturing industry*, *Industrial services*, *Other sector*. "Did this answer help you?" 👍 👎. Field "Ask your question…" + send button.

#### II. Database

Dalila's memory fits in six tables of her own; the AFI reference data is read through 24 `carte_v_*` views.

| Table | Rows | Role | Main columns |
|---|---|---|---|
| chatbot_logs | 173 | Log of questions and answers, feedback | session_id, question, answer, lang, provider, avis, traite |
| chatbot_connaissances | 85 | Knowledge base validated by AFI | question, reponse, mots_cles, lang, reponse_directe, actif |
| chatbot_sources | 150 | Extracts read from URLs | source, url, titre, contenu |
| chatbot_besoins | 22 | Need and analysis per conversation | lieux, superficie, secteurs, budget, questions, analyse |
| chatbot_etudes | 6 | Guided project studies | statut, etape, reponses, donnees, analyse |
| chatbot_rapports | 1 | Needs-analysis reports | besoin, donnees, analyse |

Row counts date from 2 November 2026 and come mostly from internal tests.

#### III. Interfacing with AI engines, sources and voice

The current interfacing relies on three elements:

- `ChatService` calls Gemini, with fallback models, or Ollama.
- `ChatbotSources` reads the configured URLs every week and keeps their text.
- Voice goes only through browser APIs, with no Tunisian voice.

Candidate APIs and models for the new languages and voice are listed below.

No single solution covers the need: Tunisian voice APIs exist, but written dialect goes mainly through open models to be self-hosted. Each team chooses and justifies its combination, based on its own measurements. These lists are a starting point (consulted on 2 November 2026), not an obligation.

The need to cover: Tunisian has no fixed spelling, mixes Arabic and French, and is often written in arabizi, where 3 = ع, 7 = ح and 9 = ق.

**Speech recognition (speech-to-text)**

| Solution | Type | Licence | What is announced | Point of attention |
|---|---|---|---|---|
| Azure Speech | Cloud API | Commercial | ar-TN in real time and batch | Real dialect and code-switching to be measured |
| Google Speech-to-Text | Cloud API | Commercial | ar-TN with models chirp_3, long, short | Real dialect and code-switching to be measured |
| ElevenLabs Scribe | Cloud API | Commercial | Arabic supported | No Tunisian dialect mentioned |
| whisper-tn-ct2 | Open model, 250 MB | Apache-2.0 | 30.4 % word error rate; mixed French and English | On a 4-core CPU, result 3 to 4 s after end of sentence |
| linto-asr-ar-tn-0.1 | Open model (Vosk) | Apache-2.0 | 4.47 % to 37.51 % word error rate depending on corpus | Code-switching described as partial |
| Whisperv3-tunisian-codeswitch | Open model | Not declared | 15.21 % word error rate on the NADI 2026 test | Licence to clarify before any production use |

The rates above come from different corpora: they cannot be compared with each other. A generic Whisper is not enough: the non-fine-tuned base model reaches 79.1 % word error rate.

**Speech synthesis (text-to-speech)**

| Solution | Type | Licence | What is announced | Point of attention |
|---|---|---|---|---|
| Azure Speech | Cloud API | Commercial | Voices ar-TN-ReemNeural and ar-TN-HediNeural | Check by listening that they really sound Tunisian |
| Google Text-to-Speech | Cloud API | Commercial | Standard Arabic ar-XA | No ar-TN voice in the part of the list consulted |
| silma-tts-derja | Open model (F5-TTS) | Apache-2.0 | Dedicated to Tunisian | No published evaluation |
| tunisian-xtts-v1 | Open model | Apache-2.0 | Dedicated to Tunisian | No published evaluation |

Arabizi must be converted to Arabic letters before speech synthesis.

**Written Tunisian (understanding and drafting)**

| Solution | Type | Licence | What is announced | Point of attention |
|---|---|---|---|---|
| ESPRIT-Derja-Qwen3-8B-v2 | Open model | Apache-2.0 | Arabic letters and arabizi; published by ESPRIT-Group | Factual answers unreliable according to its model card: reserve it for form/wording |
| Labess-7b-chat | Open model | Apache-2.0 | Answers in Tunisian | Example limited to 128 tokens; variable quality |
| TunBERT | Open model | To be checked | Classification, dialect identification | Trained on Arabic letters, not arabizi |
| TArC | Corpus and tool | CC BY-NC-SA 4.0 | Arabizi to Arabic letters | Non-commercial licence |
| TUNIZI and CTAB | Arabizi corpora | MIT (iCompass copy); CC-BY-4.0 | Training and tests | Social-media data |

Large general-purpose models, including Gemini already used by Dalila, remain to be tested. A 2025 study finds large differences between models on Tunisian. The community inventory of Tunisian resources completes this list.

**Algerian, Libyan, German and Turkish**

Voice APIs cover these languages, except for a few gaps noted below; French and English are already supported by Dalila in text.

| Language | Azure: speech-to-text and reading voice | Google: speech-to-text |
|---|---|---|
| Algerian | ar-DZ; voices ar-DZ-AminaNeural, ar-DZ-IsmaelNeural | ar-DZ: chirp_3, long, short |
| Libyan | ar-LY; voices ar-LY-ImanNeural, ar-LY-OmarNeural | Absent from the part consulted |
| German | de-DE; voices de-DE-KatjaNeural, de-DE-ConradNeural | de-DE: chirp_3, long, short |
| Turkish | tr-TR; voices to be checked in the Azure list | tr-TR: chirp_3, long, short |

As for Tunisian, a regional code does not guarantee the spoken dialect: Algerian and Libyan must be measured with real speakers.

#### IV. Technical specifications of the server and the application (Chatbot project)

**🖥️ 1. Server infrastructure (virtual machine)**

- Host / hypervisor: VMware (VMware20,1) – BIOS VMW201.00V.24504846.B64
- Operating system: Ubuntu 24.04.5 LTS (Noble Numbat) – 64-bit (x86_64) (to be migrated soon to Ubuntu 26 LTS)
- Kernel: Linux 6.8.0-147-generic
- CPU: 8 vCPU (8 sockets, 1 core per socket) – Intel Xeon Gold 6326 @ 2.90 GHz (full virtualisation)
- RAM: 16 GB allocated (VMware virtual DRAM, configured at 4800 MT/s). Currently 14 GB available (very low load, load average 0.00).
- Network (physical): NIC ens33 – speed 10 Gbps (full duplex)

**💾 2. Physical storage & performance**

- Disk type: HDD (rotational = 1)
- Total allocated capacity: 200 GB (VMware virtual disk)
- Disk performance: cached read 12,558 MB/s; buffered disk read 1,427 MB/s
- Partitioning: `/` (root) 40 GB ext4 — used 4.1 GB (11 %); `/var` 82.9 GB ext4 — used 1.8 GB (3 %); `/data` (files/PDF/photos storage) 70 GB ext4 — used 44 GB (68 %); `/boot` 2 GB ext4; `/boot/efi` 1 GB vfat; swap 4 GB.

**🐘 3. Web environment (software stack)**

- Web server: Nginx 1.24.0 (modules: HTTP/2, SSL, Gzip, RealIP, Auth Request)
- PHP: 8.3.6 (with OPcache enabled)
- Laravel: 8.83.29
- Composer: 2.7.1
- Python: 3.12.3 (installed, if needed for OCR or the chatbot)
- Database: MariaDB 10.11.14
- Database size (`dbzimetier`): 22.73 MB
- Total size of the MySQL folder on disk: 249 MB

**📦 4. Installed PHP extensions**

The server has all the standard and advanced extensions required to run AI libraries:

- Text/image processing: gd, exif, mbstring, xml, dom
- API calls / network: curl, openssl, sockets, soap
- Maths / crypto: bcmath, sodium, hash
- Database: pdo_mysql, mysqli
- Others: zip, fileinfo, intl, ffi

**📚 5. Main application dependencies (Composer)**

The application currently uses the following main packages (useful if the chatbot must interact with them):

- laravel/framework (v8.83.29)
- barryvdh/laravel-dompdf (PDF generation)
- mpdf/mpdf (advanced PDF generation)
- jeroennoten/laravel-adminlte (administration interface)
- spatie/laravel-activitylog (action logs)
- guzzlehttp/guzzle (HTTP client for API calls)
- chillerlan/php-qrcode (QR code generation)
