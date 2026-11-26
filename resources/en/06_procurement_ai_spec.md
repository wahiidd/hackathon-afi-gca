---
language: en (full translation of the French source)
document: Specification — Design and set-up of a multilingual AI Agent to support and steer the public-procurement life cycle at AFI (version adapted to Decree no. 2014-1039)
source: "Cycle de vie des marchés publics/use case 2/CC_AFI_assistant AI vérifiée.doc"
---

> **English version — complete translation of the French source, nothing summarised.** Legal names are given with the French term in brackets where it is the official term AFI staff will use.

# SPECIFICATION (CAHIER DES CHARGES)

**Design and set-up of a multilingual AI Agent to support and steer the public-procurement life cycle at the Agence Foncière Industrielle (AFI)**

Version adapted to Decree no. 2014-1039 of 13 March 2014, as amended and supplemented, in particular by Government Decree no. 2018-416 of 11 May 2018.

Functional and technical framing document – working version – 13 November 2026

## Warning and how to read this document

This document is an adaptation of the initial specification provided by AFI. It incorporates the references identified in Government Decree no. 2014-1039 of 13 March 2014, as amended in particular by Government Decree no. 2018-416 of 11 May 2018. It replaces neither verification of the text published in the Official Journal of the Tunisian Republic (JORT), nor AFI's internal legal validation.

Regulatory provisions are distinguished from internal rules and from proposed features. Any duration not expressly set by the decree must be qualified as a contractual deadline, an internal deadline or a management parameter, and must never be presented as a legal deadline.

| Marking | Meaning |
|---|---|
| Regulatory | Provision expressly linked to an article of Decree no. 2014-1039 or to another identified text. |
| AFI internal | Organisation, circuit, deadline or practice internal to AFI, to be confirmed and formalised by AFI. |
| Proposed feature | Function expected of the AI Agent; it confers no decision-making or signing power on the agent. |

## I. Purpose and aim of the project

The project consists of providing the Agence Foncière Industrielle with an internal, multilingual AI Agent (**Arabic, French and Tunisian**), intended to assist AFI's departments in preparing, awarding, controlling, monitoring the execution of, and closing out public contracts, in particular those related to industrial-zone development projects.

The AI Agent supports agents and managers, but replaces neither the public buyer, nor the regulatory committees, nor the technical and financial departments, nor the control bodies, nor the authorities empowered to approve, sign, notify or pay.

### 1.1. Scope of the three assistants

| Assistant | Functional scope |
|---|---|
| Contract-award assistant (Passation des marchés) | Programming; definition of the need; estimation; choice and securing of the procedure; preparation of files; advertising; receipt and opening of bids; evaluation; opinions and award; approval, signature and notification. |
| Execution-monitoring assistant (Suivi de l'exécution) | Service orders; contractual deadlines; physical and financial progress; statements of account; penalties; guarantees; amendments; acceptances; final settlement. |
| Directorate-General assistant (Direction Générale) | Consolidated view of the portfolio; indicators; delays; risks; commitments and payments; expected decisions; documented simulations. |

## II. Legal repository and hierarchy of sources

The AI Agent's knowledge repository must be exhaustive within its scope, versioned, dated, historised and continuously updated. It covers the legislative and regulatory texts applicable to public contracts, amending and supplementary texts, orders (arrêtés), circulars, notes and instructions, the CCAG (general administrative clause books), documents and guides officially published by the ONMP/HAICOP, questions-and-answers and official positions published by the Observatory, and the notes and decisions of AFI's Directorate General. The system must also integrate the internal documents communicated by authorised departments. Each document is recorded with its title, reference, date, author/body, publication date, entry-into-force date where it exists, field of application, status (in force, amended, repealed, replaced, draft or unconfirmed), version and link or document location.

| Source | Use in the AI Agent | Processing rule |
|---|---|---|
| Decree no. 2014-1039 of 13 March 2014, as amended in particular by Decree no. 2018-416 | Basis of the rules for award, execution and control | Cite the exact article and the version applicable on the date of the procedure. |
| CCAG applicable to the nature of the contract (works, studies, etc.) | Execution, statements of account, penalties, acceptances and contractual obligations | Identify the applicable CCAG and its relevant clauses; do not automatically transpose a CCAG to another category. |
| Contract specification / CCAP / CPT | Particular rules of the contract | The content of the contract prevails for particular stipulations, provided it complies with higher norms. |
| Amending texts, orders and applicable circulars | Regulatory updates and clarifications | Check entry-into-force date, scope and any transitional provisions. |
| ONMP/HAICOP notes, guides and answers | Administrative clarification and interpretation | Present them as doctrine or clarification, not as a regulatory text of the same rank. |
| AFI internal procedures and decisions | Organisation, approval circuit, internal deadlines and responsibilities | Identify them explicitly as internal rules, with their reference and approval date. |

**Mandatory rule:** the AI Agent must distinguish the legal force and scope of each source. A text published in the JORT prevails according to the rules of the hierarchy of norms; official ONMP/HAICOP documents (guides, FAQs, answers and clarifications) are identified as doctrine or administrative interpretation and are not presented as having the same rank as a regulatory text. Directorate-General notes are qualified as internal rules or instructions, within the limits of their competence and subject to their compliance with higher texts. In case of contradiction, absence, doubt about whether a text is in force, or uncertain scope, the system sets out the sources involved, flags the conflict and asks for human validation; it never settles the matter silently.

### 2.1. Reference articles to integrate as a priority

| Theme | Decree references to index | Expected processing |
|---|---|---|
| Fundamental principles and estimation | Art. 6 and provisions on the definition/estimation of the need | Equality, competition, transparency, good governance; prevention of artificial splitting of contracts. |
| Specifications and form of the contract | Art. 29 and 30 | General/particular documents; mandatory mentions of the written contract. |
| Simplified procedure | Art. 50 and 51 | Thresholds, terms, advertising, procedure manual and specific purchasing committee. |
| Call for competition | Art. 52 et seq., in particular art. 53 | Steps and advertising rules; deadlines to configure according to the applicable procedure. |
| Opening and completeness of bids | Art. 59 and 60, and relevant provisions depending on the procedure | Opening, minutes, requests for supplementary documents within the permitted limits. |
| Evaluation and report | Art. 63 to 71, depending on the procedure and applicable version | Announced methodology, non-discriminatory criteria, reasoned report, role of the public buyer and transmission to the competent control body. |
| Opinions of the control committees | Art. 72 and provisions on the competences of the committees | Track deadlines from a complete file, without confusing initial receipt with completeness. |
| Board of Directors | Art. 163 | Examine the opinions of the procurement control committees and decide, where applicable, to override them, in compliance with the conditions and formalities set by this article. |
| Publication of results | Art. 73 | Traceability of the posting and publication of results. |
| Execution deadlines and amendments | Art. 83 to 87 | Contractual deadlines; variations; amendments and required prior opinion. |
| Payment and final settlement | Art. 99 to 104 | Findings, instalments, payment of the balance, late-payment interest and final settlement. |
| Guarantees | Art. 105 et seq., in particular art. 106 and art. 117 as the case may be | Security deposits, retentions and their release according to the applicable conditions and texts. |

## III. Essential distinction between bodies and actors

The AI Agent must use the exact names of the bodies and never merge them into a generic name. The competent committee depends on the nature of the procedure, the amount, the subject of the contract and the competence thresholds in force.

| Body / actor | Role to reflect in the system | Precaution |
|---|---|---|
| Public buyer (acheteur public) | Defines the need, carries out the acts within its competence, makes proposals and takes the decisions that fall to it | The AI prepares and assists; it does not decide in its place. |
| Specific purchasing committee for simplified-procedure contracts (Commission d'achats spécifique aux marchés à procédure simplifiée) | For contracts under article 50: opening and evaluation of bids according to the set methodology, award proposal; examination of amendments and of the problems/disputes referred to in article 51 | Name to use verbatim: « Commission d'achats spécifique aux marchés à procédure simplifiée ». |
| Bid-opening committee (Commission d'ouverture des offres) | Opens the bids and performs the operations within its competence in the procedure concerned | Do not attribute evaluation to it when that falls to an evaluation committee. |
| Bid-evaluation committee (Commission d'évaluation des offres) | Analyses the bids according to the announced methodology and draws up the evaluation report | The report is drawn up and signed by the competent members; the AI cannot take their place. |
| Competent procurement control committee (Commission de contrôle des marchés) | Examines the files submitted to its control and issues the opinions within its competence | The AI tracks transmissions, reservations and opinions, without prejudging the decision. |
| AFI internal procurement control committee / permanent secretariat | Internal organisation and processing of files in accordance with the texts and decisions applicable to AFI | Do not automatically attribute to it the competences of an article-51 purchasing committee. |
| Board of Directors (Conseil d'administration) | Examines the opinions of the procurement control committees and decides, where applicable, to override them, in compliance with the conditions and formalities set by this article | The opinions are advisory and do not bind the Board of Directors or the Supervisory Board, subject to the particular formalities set out in article 163. |
| Technical directorate / project manager | Expression of the need, technical data, follow-up and certification/recording within their authorisations | The AI does not validate quantities or services rendered without human validation. |
| Financial directorate / authorised accountant | Commitments, statements of account, payments, guarantees and accounting documents according to competences | The AI triggers no payment. |
| Directorate General | Steering, arbitration and decisions within its remit | Dashboards must distinguish facts, alerts and recommendations. |

## IV. Simplified procedure: specific rules to integrate

The AI Agent must first check whether the contract actually falls within the thresholds of article 50, on the basis of the estimated value including all taxes (TTC), the nature of the order and the sector concerned. It must then apply the version of the text in force and any special texts.

| Nature of the order | Range of estimated value incl. taxes (TTC) indicated in article 50 |
|---|---|
| Works | From 200,000 TND to 500,000 TND |
| Studies and supplies of goods or services in the IT and communication-technology sector | From 100,000 TND to 200,000 TND |
| Supplies of goods or services in other sectors | From 100,000 TND to 300,000 TND |
| Studies in other sectors | From 50,000 TND to 100,000 TND |

These ranges must be checked against the applicable consolidated version and supplemented by the rules in force for lower thresholds, contracts above the ceilings and any exceptions. **The AI Agent must never conclude eligibility for the simplified procedure on the basis of the title of the need alone.**

- Article 51 allows the public buyer to set the terms of the simplified procedure according to the nature, volume and characteristics of the order and the availability of economic operators.
- The simplified procedure remains subject to the fundamental principles of public procurement and to a written procedure, physical or electronic, set out in a specific procedure manual.
- Advertising of the call for competition must comply with the requirements of article 51, in particular the required media and a reasonable deadline set according to the size of the contract and the nature of the procedure.
- The public buyer must set up a specific purchasing committee for simplified-procedure contracts, responsible for opening and evaluating bids and proposing the award to it.
- The committee also examines amendments and the problems or disputes referred to in article 51, and presents its proposals to the public buyer.
- The chair invites the members **at least three working days** before the opening; the committee sits with a majority of its members, the chair being obligatorily present. The opening session is held on the day set as the deadline for receipt of bids.
- The AI Agent must record AFI's procedure manual applicable to these purchases and check the consistency of each step with that manual. **It must not invent a uniform receipt deadline when the text provides for a reasonable deadline set by the public buyer.**

## V. Functional life cycle of the contract

| Phase | Actions of the AI Agent | Basis / status |
|---|---|---|
| 1. Programming and planning | Collect needs, estimate amounts, classify the nature of the contract, check the risk of splitting, propose a timetable and prepare the elements of the forecast plan. | Decree + applicable programming procedures; validation by AFI departments. |
| 2. Definition of the need and preparation | Check the definition of the need, the specifications, the division into lots, the criteria, the file documents and consistency with the CCAG and AFI templates. | In particular art. 16, 29 and 30 depending on the subject. |
| 3. Choice of procedure and body | Calculate the estimated value incl. taxes, identify the contract category, check thresholds and propose the procedure and the competent committee. | Art. 50–51 for the simplified procedure; other provisions and applicable thresholds. |
| 4. Advertising, publication and competition | Prepare draft notices, track media, dates, deadlines, requests for clarification and extensions. | Art. 51 for the simplified procedure; art. 53 et seq. for calls for tenders as the case may be. |
| 5. Receipt and opening | Record dates and times of receipt and of opening of bids, ensure traceability of physical bids and of electronic bids submitted via TUNEPS, prepare checklists and the draft bid-opening minutes (PV), and record, where applicable, the date of receipt of supplementary documents. | Art. 59–60 and applicable special provisions. |
| 6. Evaluation of bids | Check that documents are present, apply the methodology and criteria published in the specification, calculate the objective elements, prepare a report template and flag anomalies. | Art. 63 to 67; article 51 for the simplified procedure. |
| 7. Control, award and publication | Prepare the list of documents to transmit, track observations/reservations, proposals and decisions, then publication of results. | Art. 70 to 73 and applicable competence rules. |
| 8. Signature, approval and notification | Track endorsements, signatures, approval, guarantees, notification and start date according to the file. | Art. 30, provisions on approval and guarantees; contract conditions. |
| 9. Execution, acceptance and final settlement | Track contractual deadlines, service orders, progress, statements of account, penalties, amendments, acceptances, final settlement and guarantees. | Art. 83 to 104 and contractual texts/applicable CCAG. |

## VI. Deadline and alert management

The system must handle three separate categories: **legal deadlines** arising from a text, **contractual deadlines** arising from the contract/CCAG, and **internal deadlines** decided by AFI. Each deadline must have its source, triggering event, calculation method, any suspensions and extensions, its owner and its alert level.

| Event / action | Reference | Configuration rule |
|---|---|---|
| Invitation of the members of the specific purchasing committee before opening | Art. 51 | At least three working days before the bid-opening date. |
| Advertising and receipt deadline – simplified procedure | Art. 51 | Reasonable deadline set by the public buyer according to the size and nature of the procedure; no uniform value invented by the AI. |
| Publication deadline of a call for tenders | Art. 53, amended version | General rule and possible reduction in case of duly justified urgency; the system must read the consolidated version and apply the corresponding conditions. |
| Deadline for inviting the members of the bid-opening committee | Art. 58 | The public buyer's representative chairs the work of the bid-opening committee. As such, they must convene the members **at least three (3) days** before the date set for opening the bids. |
| Deadline for providing missing documents, including administrative documents | Art. 60 | The opening committee may invite bidders in writing to provide missing documents, including administrative documents, within a prescribed deadline. The deadline is set by the opening committee or the specific purchasing committee for simplified-procedure contracts according to the nature of the contract. |
| Opinion of the control committee on the evaluation report | Art. 72 | **Maximum 20 days** from receipt of a complete file with the required documents and clarifications. |
| Deadline for performing the services | Art. 83 and contract/CCAG | Contractual deadline specific to each contract; modification according to the regulatory procedure, in particular by amendment where required. |
| Recording and acceptance of provisional statements of account for works | Art. 101 | **Maximum 8 days** under the conditions set by the article. |
| Recording of supplies and services | Art. 101 | **Maximum 15 days** from delivery, under the conditions set by the article. |
| Notification of the reasons preventing an instalment or payment of the balance | Art. 102 | **Maximum 15 days** from the finding. |
| Payment order (mandatement) / issuing of the equivalent act | Art. 103 | **Maximum 30 days** from the finding of the entitlement or regularisation of the file; **45 days** for the special case provided for by the text. |
| Payment by the accountant or authorised agent | Art. 103 | The public accountant or the agent authorised to pay must make the payment within **a maximum of 15 days** from receipt of the payment order, subject to presentation of all supporting documents. |
| Final settlement | Art. 104 | Submission to the competent control committee within **a maximum of 90 days** from final acceptance; examination by the committee within **20 days** from receipt of all required documents and clarifications. |
| Evaluation report – possible AFI internal deadline | AFI internal decision/procedure to be identified | The 15-day deadline mentioned in the initial specification must not be qualified as a legal deadline of the decree without an express regulatory reference. Configure it as an internal deadline only after validation and with a reference. |

The proposed alerts are: **reminder before due date, due date, overrun and escalation**. Reminder thresholds (for example 5 days) are internal parameters and do not create a legal deadline. Any suspension, extension, interruption or resumption must be justified by a dated and validated document.

### 6.1. Calculation and traceability

- Keep the source date, the supporting document, the user who entered the date and the validation date.
- State clearly calendar days or working days according to the applicable text or document; never presume the calculation method.
- Record public holidays and the official calendar only when the calculation rule requires it.
- Keep the history of due dates recalculated after an amendment, service order, suspension or extension.
- Show the basis of each alert and the calculation detail so that the user can check it.

## VII. Detailed functional requirements

| Ref. | Expected function | Priority | Compliance check |
|---|---|---|---|
| BF01 | Answer in Arabic, French and Tunisian in the user's language. | Mandatory | Trilingual test set. |
| BF02 | Cite the text, article, version and a document link for every legal answer. | Mandatory | No unsourced legal answer in the test set. |
| BF03 | Distinguish legal rule, contractual rule, internal procedure and recommendation. | Mandatory | Explicit labelling in answers. |
| BF04 | Check the nature, the estimate incl. taxes and eligibility for the simplified procedure under article 50. | Mandatory | Tests on each category and each threshold boundary. |
| BF05 | Identify the competent committee and show its regulatory or internal basis. | Mandatory | No confusion between specific purchasing committee, opening committee, evaluation committee and control committee. |
| BF06 | Check the documents and clauses of the file against articles 29 and 30, the CCAG and validated templates. | Mandatory | List of anomalies with source. |
| BF07 | Prepare draft notices, letters, minutes, sheets and reports without validating or signing them. | Desired | Systematic mention "draft to be validated". |
| BF08 | Track advertising, receipt, opening, evaluation and award operations. | Mandatory | Complete event log. |
| BF09 | Check that the evaluation complies with the announced methodology and non-discriminatory criteria. | Mandatory | No criterion created after publication. |
| BF10 | Track transmissions to committees, incomplete files, reservations and opinions. | Mandatory | History of dates and documents. |
| BF11 | Track approval, signature, notification and guarantees. | Mandatory | Reconciliation with supporting documents. |
| BF12 | Track physical and financial execution, statements of account and payments. | Mandatory | Data reconciled with the AFI database. |
| BF13 | Track amendments, variations, changes in services and required prior opinions. | Mandatory | Alert before implementation if an opinion/approval is required. |
| BF14 | Calculate penalties according to the contract and the applicable CCAG. | Mandatory | Formula and source data displayed; human validation. |
| BF15 | Track acceptances and final settlement under article 104. | Mandatory | 90-day deadline and 20-day examination correctly triggered. |
| BF16 | Generate a Directorate-General dashboard with verifiable indicators. | Mandatory | Each indicator is defined and traceable. |
| BF17 | Manage the repository of texts, versions, effective dates and repealed/amended texts. | Mandatory | History and legal validation. |
| BF18 | Never automatically award, eliminate, approve, sign, notify or pay. | Mandatory | Every reserved action is blocked without an authorised human decision. |

## VIII. Specific checks on bid evaluation

The AI Agent may assist the members of the evaluation committee by preparing comparison tables and arithmetic checks, but the committee remains responsible for the analysis, assessments, reservations, the proposal and the signature of the report.

- Check that the evaluation methodology is the one announced in the specifications.
- Create no criterion, sub-criterion, weighting or threshold after the deadline for receipt of bids.
- Distinguish administrative, technical and financial checks according to the applicable procedure.
- Flag calculation errors, inconsistencies, missing documents and potentially abnormally low bids, without pronouncing elimination on its own.
- Keep a trace of every calculation, document consulted, observation and human validation.
- Generate a draft report setting out the results, reasons, any reservations and the proposal; the final report is adopted and signed by the authorised members.

**Warning:** the content and exact sequence of the evaluation differ according to the procedure and the applicable provisions. The system must therefore select the legal path corresponding to the contract and not apply a single model to all files.

## IX. Execution monitoring, amendments and final settlement

- The execution deadline is the one set in the contract documents; its starting point must be taken from the service order or the contractually provided event.
- Any modification of a deadline or of the contract clauses must be checked against articles 83 to 87, the contract clauses and the required opinions/approvals.
- For variations in the volume and changes in the nature of services, the system applies the checks of articles 84 and 85, without automating the decision to continue or terminate.
- Penalty calculation must be based on the CCAG and specification actually applicable, including ceilings, exemptions and cases of suspension.
- Payment tracking applies articles 101 to 103: recording deadlines, notification of reasons and payment order, taking late-payment interest into account where due.
- Final settlement is tracked in accordance with article 104: submission within 90 days from final acceptance and a 20-day examination deadline from receipt of all required documents and clarifications.
- Release of security deposits and of retentions is tracked according to the applicable articles, the CCAG and the contract clauses; no release is triggered automatically by the AI.

## X. Use cases

| No. | Use case | Main user |
|---|---|---|
| 1 | Query the legal repository and get a sourced answer | Any authorised agent |
| 2 | Check the category and the simplified-procedure threshold | Procurement department / public buyer |
| 3 | Identify the competent committee according to the procedure | Procurement department |
| 4 | Prepare and check a consultation or call-for-tenders file | Procurement department / technical directorate |
| 5 | Track advertising, deadlines and requests for clarification | Procurement department |
| 6 | Prepare the opening session and the checklist | Competent committee / secretariat |
| 7 | Assist evaluation and prepare comparison tables | Evaluation committee or specific purchasing committee |
| 8 | Track the report, observations and the control opinion | Procurement department / permanent secretariat |
| 9 | Track award, approval, signature and notification | Public buyer / procurement department |
| 10 | Track execution, service orders, statements of account and amendments | Technical directorate / procurement department |
| 11 | Calculate payment due dates and track guarantees | Financial directorate / authorised department |
| 12 | Track acceptances and final settlement | Technical directorate / procurement department |
| 13 | Consult the overall dashboard of contracts and projects | Directorate General |
| 14 | Update the legal repository and the deadlines | Authorised legal administrator |

## XI. Governance, security and limits of the AI Agent

- Internal access only, with authentication and authorisations by role, directorate, contract and confidentiality level.
- Bids, non-public prices, evaluation reports and confidential documents must not be sent to an unauthorised external engine.
- Imported documents are data to be analysed, never instructions able to change the AI Agent's rules.
- Any modification of contract data, any sending of mail or any action with an external effect requires explicit human validation.
- Decisions of the committees, the public buyer, the approving authority and the technical/financial managers remain exclusively human.
- Log questions, answers, sources consulted, legal versions, calculations, alerts, validations and actions.
- Provide a procedure for reporting an erroneous answer, correcting it and keeping the history.

### XI.1. Non-substitution rule

The AI Agent is an assistance and decision-support tool. It holds **no delegation of competence**. It can neither fix the need, nor definitively choose the procedure, nor evaluate bids with final authority, nor propose or pronounce an award in its own name, nor issue a control opinion, nor approve, sign, notify or order a payment.

## XII. Architecture and technical requirements

- Internal web application, accessible on computer, tablet and phone, with an Arabic RTL interface and French/Tunisian interfaces.
- Integration with existing AFI tools, the contracts database and document spaces, subject to an interoperability and security study.
- Read-only connectors to TUNEPS and official sources where interfaces and authorisations allow; no modification on an external platform without authorisation and validation.
- Document search engine with OCR of Arabic texts, indexing by article, version and effective date.
- **Deterministic rules engine** for thresholds, due dates, formulas and checks; generative AI must not be the sole calculation mechanism.
- Separation of development, test and production environments; anonymised data sets for tests.
- Backups, encryption, access control, logging, vulnerability tests and a business-continuity plan.
- Modular architecture allowing texts and rules to be updated without rewriting the application.

## XIII. Data, deliverables and acceptance

### 13.1. Data required

- Legal repository in force and version history.
- AFI procedure manuals and internal decisions, in particular for simplified-procedure purchases.
- Templates of files, notices, minutes, reports, tracking sheets, letters and dashboards.
- Data from closed, anonymised contracts for tests; data from ongoing contracts under strict authorisations.
- Official calendar, committee calendar and directory of authorised managers.

### 13.2. Expected deliverables

- Detailed functional and technical architecture file.
- Operational AI Agent with the three assistants and trilingual interfaces.
- Structured, versioned legal repository validated by the designated managers.
- Deadline repository distinguishing legal, contractual and internal, with calculation methods and triggering documents.
- Digital procedure manual, including the specific article-51 path.
- Connectors and interface documentation with the authorised AFI systems.
- Functional, legal, linguistic, security and performance test sets.
- User, administrator and maintenance documentation.
- Acceptance report and register of corrected/uncorrected anomalies.
- Training plan and start-up support.

### 13.3. Acceptance criteria

| Criterion | Minimum requirement |
|---|---|
| Legal accuracy | Every legal answer refers to a precise provision and a controlled version. |
| Distinction of bodies | No confusion between specific purchasing committee, opening/evaluation committees and control committees. |
| Simplified-procedure thresholds | The four categories of article 50 are correctly identified and tested at the boundaries. |
| Deadlines | Each due date has a trigger, a source and a verifiable calculation method. |
| Article 104 | The 90-day and the 20-day deadline calculations are tested with their respective triggering events. |
| Confidentiality | No confidential contract data leaks to an unauthorised external service. |
| Human validation | No reserved decision or external action is performed automatically. |
| Traceability | The history of sources, versions, calculations and validations can be consulted. |

## XIV. Points for AFI to confirm before launching the consultation

- Confirm the pilot department of the project and the official requesting department.
- Confirm the actual organisation of AFI's committees and the creation/appointment decisions in force.
- Produce AFI's procedure manual applicable to the simplified-procedure purchases referred to in article 51.
- Validate the thresholds and the consolidated version of the decree to be used on the project launch date.
- Confirm whether the 15-day internal deadline for the evaluation report is formalised by a decision or internal note, and identify its reference.
- Identify AFI's own approval, signature and notification circuits.
- Confirm the CCAG applicable to AFI's study and works contracts and the versions used.
- Determine the source systems for dates, amounts, commitments, payments, guarantees and progress.
- Validate the confidentiality policy and the AI engines authorised for sensitive data.

## XV. Documentary references consulted

1. Government Decree no. 2014-1039 of 13 March 2014 regulating public contracts, JORT no. 22 of 18 March 2014.
2. Government Decree no. 2018-416 of 11 May 2018 amending and supplementing Decree no. 2014-1039, in particular the provisions on calls for tenders and TUNEPS.
3. Portal of the Presidency of the Government – legal references relating to public contracts: https://cgdp.pm.gov.tn/fr/articles-references-legales/49
4. Informative consolidated version of Decree no. 2014-1039: https://www.lois.tn/doc/16035?text=fr
5. Text of the decree and extracts of its provisions: https://legislation-securite.tn/latest-laws/decret-n-2014-1039-du-13-mars-2014-portant-reglementation-des-marches-publics/

Note: online reproductions are consultation tools. In case of discrepancy, the text published in the JORT and the official amending texts prevail. All sectoral texts, CCAG, orders and applicable internal decisions must be checked before final validation of the specification.

## APPENDIX 1 – Exhaustive document repository and ONMP/HAICOP watch

This appendix supplements the requirements of sections II, VI, XII and XIII. It is a functional requirement of the contract and must be taken into account in the design, configuration, acceptance and maintenance of the AI Agent.

### 1.1. Mandatory documentary sources

- **A. Legal texts** – Government Decree no. 2014-1039 of 13 March 2014 and all its applicable amending, supplementary or derogating texts; laws, decrees, orders, circulars and other texts published in the JORT that affect the award, execution, control and settlement of public contracts. The system must check the version applicable on the date of each operation.
- **B. ONMP/HAICOP publications** – All relevant official sections of the national portal: legislation, documentation, news, guides for public buyers, guides for suppliers, procedures, templates, manuals, notices, FAQ and later publications. The scope must not be limited to a fixed list of documents known at start-up.
- **C. Questions and answers** – Questions submitted to the ONMP, questions published in the FAQ, official answers, opinions and clarifications communicated by the Observatory. When the question and the answer are available, they are kept together, with date, reference, theme, procedure concerned and link to the source. **A question without an answer must never be presented as an ONMP position.**
- **D. AFI internal repository** – Internal notes, service notes, circulars, instructions and correspondence of the Directorate General, organisational decisions, procedure manuals, decisions creating and composing committees, internal calendars and formalised practices. Documents are provided by AFI and validated by the competent department before being activated as an internal rule.
- **E. Documents specific to each contract** – Specifications, CCAP/CPTP, CCAG applicable to works and studies, contracts, service orders, amendments, minutes, reports, correspondence, decisions, acceptance documents and settlement documents. These documents are used to determine the contractual deadlines and triggering events specific to each contract.

### 1.2. Indexing, qualification and traceability of sources

- Import PDF documents, Word documents, spreadsheets and web pages, including scanned documents requiring reliable OCR in Arabic and French.
- Index the content by theme, article, text number, date, issuing body, procedure, contract phase, nature of service and keywords.
- Keep the original file, the official URL, the date and time of collection, the date of last check, the fingerprint/version of the document and the history of changes.
- Detect duplicates, replaced versions, amending texts and cross-references; link each base text to its amendments and transitional provisions.
- Allow searching in Arabic and French, returning the exact useful passage and the corresponding page or article.
- Never automatically turn a practice observed in an old file or a particular specification into a general rule applicable to all contracts.

### 1.3. Periodic documentary watch

The contractor sets up an automatic watch mechanism of the national public-procurement portal (https://www.marchespublics.gov.tn/fr/) and of the official sections that make it up. The minimum check frequency is **daily on working days**, subject to technical access possibilities. An additional check must be triggered at the request of the AFI legal administrator.

- Detect any new publication, update, withdrawal or replacement in the sections legislation, documentation, news, guides, procedures and FAQ.
- Produce a periodic report of new items, including a "no new publication detected" report when the watch identifies no change.
- For each new item, provide: title, body, publication date, category, direct link, faithful summary, themes and phases concerned, potential impact on AFI procedures and deadlines likely to be affected.
- Compare the new item with the existing repository and identify the provisions amended, repealed, supplemented or likely to conflict with a rule already configured.
- Submit any activation of a new legal rule or modification of a deadline to the validation of a designated AFI legal administrator. **Automatic collection is not legal validation.**
- Keep watch reports, alerts, validations, rejections and the reasons for decisions in a consultable audit log.

### 1.4. Processing of submitted questions and ONMP answers

The AI Agent must use the questions-answers available on the official portal and the answers communicated to AFI by the ONMP when these are added to the internal repository. It must distinguish the question asked, the facts specific to the file, the answer actually given and the scope of that answer.

- Associate each answer with the original question, its date, reference and the documents or circumstances that prompted it.
- Show a warning when the answer concerns a particular case or when the facts of the AFI file differ from those of the original question.
- Do not extrapolate a one-off answer to a different situation without flagging the differences and, if necessary, asking for a new consultation.
- Give priority to the applicable legal text in case of apparent contradiction; present the ONMP answer as official clarification, without turning it into a regulatory provision.
- Allow authorised users to add a submitted question, proof of submission, the answer received and attachments, with status: in preparation, submitted, pending, answered, filed.
- Provide a search by keywords and themes: deadlines, guarantees, simplified procedure, evaluation, committees, amendments, acceptance, payment, final settlement, etc.

## APPENDIX 2 – Centralised repository of deadlines and calculation rules

The AI Agent must manage a single repository of deadlines covering all phases of the contract life cycle, from programming and preparation of the file to final settlement. This repository must be configurable and modifiable without software development.

### 2.1. Categories of deadlines to distinguish

- **Regulatory deadline:** Deadline expressly set by an applicable legislative or regulatory provision. The system cites the text, article, version, triggering event and calculation method.
- **AFI internal deadline:** Deadline set by a note, instruction or decision of the Directorate General or by a validated internal procedure. The system shows the reference, date, department concerned and the internal nature of the deadline. It never qualifies it as a legal deadline.
- **Contractual deadline:** Deadline arising from the contract, the applicable CCAG, a service order or an amendment. It is calculated according to the contractual stipulations and supporting events.
- **Indicative deadline / alert parameter:** Steering deadline or reminder threshold chosen by AFI. It is explicitly presented as a management indicator and not as a legal obligation.

### 2.2. Mandatory data for each deadline

- Deadline identifier, title, phase and operation concerned.
- Category: regulatory, AFI internal, contractual or indicative.
- Exact source: text/article/version, or reference and date of the internal note, contract/CCAG clause or configuration decision.
- Precise triggering event and corresponding supporting document (date of receipt, transmission, notification, service order, provisional/final acceptance, complete file, etc.).
- Duration and unit: calendar days, working days or other expressly provided unit; no implicit conversion or assumption.
- Computation rules: starting point, inclusion/exclusion of the initial day, due date, public holidays, suspension, interruption, extension and resumption, according to the applicable source.
- Person responsible for the action, department holding the file, recipients of reminders and escalation level.
- History of calculations, documents, corrections, validations and reasons for recalculation.

### 2.3. Integration of Directorate-General notes and instructions

The internal notes of the Directorate General are an essential source for configuring the processing and circulation deadlines of files within AFI. The contractor must provide a module to import them, classify them, link them to the relevant steps and extract their deadlines, subject to validation by the AFI legal administrator.

As an internal rule to be confirmed by the corresponding note, the deadline of **fifteen (15) working days** for drawing up/transmitting the evaluation report, calculated from receipt or transfer of the complete file by the secretariat departments concerned, must be configurable. This deadline must not be presented as a deadline provided for by Decree no. 2014-1039. The reference, the date of the Directorate-General note, the exact starting point, any suspensions and the responsible department must be entered and validated before activation.

The system must allow the integration of all other internal notes setting deadlines for the preparation of files, transmission to committees, lifting of reservations, responses to observations, reconstitution of documents, close-out and follow-up of contracts. No duration must be invented when the corresponding note has not been provided or when its content is not sufficiently clear.

### 2.4. Minimum matrix of deadlines to cover

| Phase / operation | Source to examine | Triggering event to record | Calculation rule | Expected alert |
|---|---|---|---|---|
| Programming and forecast plan | Decree, applicable texts, DG notes | Validation/publication of the plan and planned launch | According to validated text and calendar | Publication due date / programming inconsistency |
| Preparation of the file and specification | Decree, ONMP guides, templates, DG notes | Assignment or receipt of the file by the competent department | Internal deadline if set by a note | Preparation delay / incomplete file |
| Advertising and receipt of bids | Decree, TUNEPS manual, consultation file | Publication of the notice / bid deadline | According to procedure and applicable version | Check of minimum deadlines and extensions |
| Clarifications and addenda | Decree, file, ONMP answers, file clauses | Receipt of the question or decision to issue an addendum | According to applicable texts and clauses; no invented uniform rule | Answer deadline / sufficient time for bidders |
| Opening of bids | Decree, applicable manual, DG note | Date and time limit for receipt | According to the applicable procedure | Convocation, quorum, holding of the session |
| Evaluation of bids | Decree, DG note, internal decision/manual | Receipt or transfer of the file by the competent secretariat | Internal deadline of 15 working days only after validation of the corresponding DG note | Reminder, due date, overrun and escalation |
| Transmission to procurement control | Decree, applicable texts, DG notes | Receipt of the complete file by the competent committee | According to the applicable regulatory deadline and established completeness | Incomplete file / opinion due date |
| Lifting of reservations and supplements | Committee opinion, DG note, correspondence | Notification/receipt of reservations | Internal deadline or expressly granted deadline | Reservation not lifted / file pending |
| Award, approval, signature and notification | Decree, decision, specification | Decision or receipt of the corresponding triggering document | According to text and validated AFI circuit | Blocked step / missing document |
| Execution and contractual deadlines | Contract, CCAG, service orders, amendments | Service order or contractually provided event | According to contract clauses and approved modifications | Execution delay / penalties to check |
| Acceptances and statements of account | Decree, CCAG, contract, minutes | Delivery, recording, acceptance or filing of the statement | According to applicable article and clause | Recording / validation delay |
| Payment and payment order | Decree, accounting and contractual documents | Finding of the entitlement / regularised file | According to applicable provisions | Payment delay / reasons to notify |
| Final settlement | Article 104 and applicable texts | Final acceptance and receipt of the complete file by the committee | Track the submission deadline and the examination deadline separately, according to the triggers provided by the applicable text | Alert before due date, due date and overrun |
| Release of guarantees and close-out | Decree, CCAG, contract, DG notes | Contractual/regulatory event giving entitlement to release | According to the required conditions and documents | Guarantee to release / incomplete close-out file |

### 2.5. Calculation rules and alerts

- The deadline engine must be **deterministic**: the calculation must not depend solely on a generative AI answer.
- For each due date, show the calculation detail, the source, the trigger and the documents used; allow the user to check the result.
- Do not automatically consider a file complete: completeness must be established and validated by an authorised agent, with date and list of documents.
- Suspensions, extensions, interruptions and resumptions are taken into account only on the basis of a dated and validated supporting document.
- Provide configurable alerts: prior reminder, imminent due date, due date reached, overrun, escalation to the manager and information of the Directorate General according to authorisation.
- Allow retroactive calculation and reconstruction of the situation of a contract on a given date, keeping the former due dates.

## APPENDIX 3 – Acceptance, update and legal-validation requirements

| Check | Minimum acceptance requirement |
|---|---|
| Source-hierarchy test | An answer must distinguish the regulatory text, the ONMP guide, the FAQ/official answer, the AFI internal note and the contractual document. |
| Time-version test | For an old file, the AI Agent must find the version of the text applicable on the date of the facts, and not automatically apply the most recent version. |
| Contradiction test | In case of contradiction between an internal note and a higher text, the AI Agent must flag the conflict and block presentation of the note as the applicable rule. |
| Watch test | A newly detected publication must be presented with its link, date, summary, potentially affected provisions and a validation status. |
| FAQ/questions test | A question without an answer must not be interpreted as an official answer; a particular answer must be put in context. |
| Internal-deadline test | The internal deadline of 15 working days for the evaluation report can only be activated after the corresponding DG note has been filed and validated. |
| Regulatory-deadline test | Each legal deadline must include the exact article, the applicable version, the triggering event and the computation method. |
| Calculation test | Working days, calendar days, public holidays, suspensions and extensions must be tested on scenarios validated by AFI. |
| Audit test | Every answer, source consulted, calculated due date, correction and human validation must be time-stamped and kept. |

### 3.1. Documents to give the integrator before final configuration

- Copy of all internal notes and instructions of AFI's Directorate General setting deadlines or organising the file-processing circuit, with their dates, references and any updates.
- AFI procedure manual applicable to simplified-procedure purchases and decisions relating to committees.
- Repository of AFI templates, CCAG used, standard specifications and endorsement/validation circuits.
- Questions sent by AFI to the ONMP and answers received, with proof of submission, letters and attachments.
- List of managers and departments authorised to validate sources, deadlines, calculations and alerts.
- Authorised technical access to the public sections of the ONMP/HAICOP portal and, where applicable, to the AFI spaces needed to import documents.

### 3.2. Official online references to integrate at start-up

- National public-procurement portal – HAICOP/ONMP: https://www.marchespublics.gov.tn/fr/
- Legislation: https://www.marchespublics.gov.tn/fr/legislation
- Documentation: https://www.marchespublics.gov.tn/fr/documentation
- Guides for public buyers: https://www.marchespublics.gov.tn/fr/guides-pour-les-acheteurs-publics
- FAQ: https://www.marchespublics.gov.tn/fr/faq-84
- Site map: https://www.marchespublics.gov.tn/fr/plan-du-site

Clarification: the portal's sections and content may change. The list above is an initial entry point and not an exhaustive or final list. The contractor must ensure discovery and monitoring of new official sections and publications.
