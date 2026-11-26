# Mind map — data sets and how the cahiers des charges relate

Companion to [MINDMAP.md](MINDMAP.md), which is organised by file. This map is organised by **relations**: which document defines, refines, feeds or contradicts which other. Numbers in brackets are the files in `fr/`, `en/`, `ar/`.

## How to read this document

The cahiers des charges fall into two families, one per agent, both resting on a legal layer. **Afifa's** documents say what an investor must be told and which data the answer comes from. **Afif's** documents say how AFI must run a procurement under the decree. Part 1 shows which document depends on which. Part 2 shows where the two families meet. Part 3 lists each link and what it changes for the build. Part 4 lists the data both agents share. Overall, our work is **one shared data backbone with two agents on top**. Every answer either agent gives must trace back to a document, an article or a database row.

## 1. Overview

> **Reading part 1**
>
> **What it explains:** the overall structure. Each spec defines requirements, each data set supplies facts, and the laws give both of them their legal basis.
>
> **What it means:** Afifa is an information-and-guidance agent built on real AFI data. Afif is a compliance-and-deadlines agent built on the decree and on AFI's own spreadsheets.
>
> **What our work will contain:** for **Afifa**, search over `afi.sql` and the zone specs, returning answers that cite their source in FR/AR/EN. For **Afif**, a deterministic rules engine for thresholds, deadlines and penalties, an import of the plan and tracker, and legal Q&A with article references.
>
> **How it is oriented:** the specs tell us *what* to build and the data tells us *what is true*. We build from the data and test against the specs (BF/BNF and BF01–18).

```mermaid
flowchart TB
  subgraph LAW["Legal layer"]
    L1["Law 91-37 (1991) creating AFI<br/>+ Law 97-31 (1997)"]
    L2["Decree 2014-1039<br/>+ Decree 2018-416"]
  end

  subgraph DALILA["Afifa — investor agent"]
    CC1["Afifa CC [01]<br/>BF1–24 · BNF1–19"]
    DECK["DALILA deck [11]<br/>3 pillars · personas"]
    SQL[("afi.sql [10]<br/>zones · lots · KB · logs")]
    ZCC["23 zone CCs [12]<br/>Titre IV obligations<br/>Titre V urbanism"]
  end

  subgraph DALI["Afif — procurement agent"]
    NEEDS["Functional needs [05]<br/>1 agent · 4 modules"]
    SPEC["Detailed AI spec [06]<br/>3 assistants · BF01–18"]
    PLAN[("Annual plan 2026 [07]<br/>26 AO · 5 consultations")]
    TRK[("Tender tracker [08]<br/>J0 · J60 · J90 · J120")]
    PEN["Late penalties [09]<br/>rate/day · cap 5 %"]
  end

  DECK -- "refines (personas, expected answer)" --> CC1
  CC1 -- "reads data from" --> SQL
  SQL -- "zone_documents lists 61 CCs<br/>(23 supplied)" --> ZCC
  DECK -- "Pillar 1: allowed / forbidden activities" --> ZCC
  L1 -- "forfeiture clause (art. 26)" --> ZCC

  SPEC -- "detailed legal version of" --> NEEDS
  L2 -- "thresholds · deadlines · organs" --> SPEC
  PLAN -- "planned date → column L" --> TRK
  SPEC -- "BF14 penalty calculation" --> PEN
  NEEDS -- "§3.2 indicative penalties" --> PEN
  SPEC -- "art. 50 thresholds tested on 10 'simplified' rows" --> PLAN
  NEEDS -- "J60/J90/J120 alerts" --> TRK

  PLAN == "works on the same zones Afifa sells" ==> ZCC
```

## 2. The bridge: zones in the 2026 works plan

> **Reading part 2**
>
> **What it explains:** the link between the two agents. The works Afif tracks are what turns a planned zone into an available one for Afifa.
>
> **What it means:** the progress of a procurement changes what Afifa can tell investors: which zones are in progress, when they open and which lots exist.
>
> **What our work will contain:** a zone mapping table linking each zone's name to its `code_zone`, and a status passed from Afif to Afifa ("zone under development, works awarded, expected start …").
>
> **How it is oriented:** start with the 7 zones that have both a spec and a plan row. Ask AFI for the 6 specs that are missing. This link is our differentiator in the demo.

Afif's procurement plan pays for the development works. The zones built by these works are the zones Afifa later sells. A works contract in [07] can therefore change the data Afifa answers from: the lot stage, the amenities and the date a zone becomes available.

```mermaid
flowchart LR
  subgraph HAVE["Zone CC on hand"]
    RM["Ras El Marj — CC 2022<br/>plan rows 18, 19, 25 (13 M DT works)"]
    ST["Staftimi Kébili — CC 2017<br/>plan rows 23, 24 (lot 1, 50 ha)"]
    KE["Le Kef extension — CC 2018<br/>plan row 6"]
    KA["Kasserine — CC 2011<br/>plan row 3 (fibre, ZI 2 & 3)"]
    KT["Kastilia Tozeur — CC 2018<br/>consultation 5 (fibre)"]
    BK["Béni Khalled — CC 2017<br/>plan row 21 (extension study)"]
    MG["Mghira 1–3 — CCs<br/>plan row 20 + consult. 1 (Mghira 5)"]
  end
  subgraph MISS["CC listed in afi.sql but NOT supplied"]
    SB["Sbikha 2 — plan rows 1, 2 · tracker row 1"]
    KO["Kondar 02 — plan rows 10, 11 · tracker rows 2, 3"]
    MH["Mahres — plan rows 4, 5"]
    OL["Om Laadham — plan rows 14, 15"]
    SJ["Sejnane — consultation 4"]
    BF["Bouficha — consultation 3"]
  end
  PLAN[("Annual plan 2026 [07]")]
  PLAN --> RM & ST & KE & KA & KT & BK & MG
  PLAN --> SB & KO & MH & OL & SJ & BF
  TRK[("Tracker [08]")] --> SB
  TRK --> KO
```

## 3. Relations inside each family

> **Reading part 3**
>
> **What it explains:** each relation in detail. *Refines* means read both documents together. *Feeds* means one is the data source of the other. *Differs* or *blocks* means the documents conflict.
>
> **What it means:** conflicts are not bugs to hide. They are exactly where an agent can give a wrong answer.
>
> **What our work will contain:** one test case per conflict: the olive-oil plant vs the oil-mill ban, the 4-month vs 18-month clocks, and 15 calendar days vs 15 working days. Plus the 3 personas run against real data.
>
> **How it is oriented:** when two sources disagree, the agent shows both with their sources and escalates to a human; it never picks silently. This is how we demonstrate reliability (BNF and BF03).

| From | Relation | To | What it means for the build |
|---|---|---|---|
| DALILA deck [11] | refines | Afifa CC [01] | The deck adds personas, the expected dialogue and the "4 months after the allocation letter" rule. The CC holds the formal requirements. |
| Afifa CC [01] | reads | afi.sql [10] | The `[[ZONE:…]]` and `[[LOT:…]]` tags and the degraded mode depend on `chatbot_connaissances`. |
| afi.sql `zone_documents` | points to | Zone CCs [12] | 61 references; only 23 PDFs supplied. |
| KB Q&A #88 / #89 | answers from | Zone CCs, Titre IV / V | These cover buyer obligations and building rules, so their answers must cite the zone's own article. |
| Zone CCs, art. 24 | ⚠ differs from | Deck "4 months" | The deck's 4 months runs from the allocation letter to the contract. The CC's 6/12-month fence and 18/36-month build deadlines run from the contract. These are two separate clocks. |
| Zone CCs, art. 26 | cites | Law 91-37 / 97-31 | Forfeiture if production does not start on time. |
| Zone CCs, Titre V art. 1 | ⚠ blocks | Deck example (olive oil, Sfax) | 15 zones ban oil mills. |
| Detailed spec [06] | refines | Functional needs [05] | [05] says one agent with 4 modules; [06] says 3 assistants. Build one agent and treat the assistants as views of it. |
| Detailed spec [06] | applies | Decree 2014-1039 | Art. 50 thresholds; deadlines from art. 51, 58, 60, 72 and 101–104. |
| Plan [07] | feeds | Tracker [08] | The tracker's "date of insertion in the annual plan" column comes from the plan. |
| Tracker [08] | ⚠ differs from | Detailed spec [06] | The sheet uses 15 calendar days; the spec says 15 working days (DG note). |
| Penalties [09] | implements | [05] §3.2 · [06] BF14 | Formula: rate/day × amount excl. VAT, capped at 5 %. Human validation required. |
| Plan [07] | develops | Zones sold by Afifa | See section 2. |

## 4. Shared data both agents touch

> **Reading part 4**
>
> **What it explains:** the data both agents use.
>
> **What it means:** a zone has to be the same object everywhere: in the database, the zone spec, the plan and the tracker.
>
> **What our work will contain:** shared reference tables (zones, official sources, brand tokens) and one backend.
>
> **How it is oriented:** two front ends on one backend. A **public** one (Afifa: restricted views, no personal or contract data) and an **internal** one (Afif: authenticated, nothing sent to unauthorised external models).

- **Zone identity:** `zones.code_zone` and the zone name (Arabic/French). The plan and the tracker name zones only in free Arabic text, so a name-to-code mapping table is needed to link them.
- **Official sources:** SICAD, APII, TIA and APIA for Afifa; ONMP/HAICOP and lois.tn for Afif.
- **Brand and UI:** reference [13] applies to both interfaces.

