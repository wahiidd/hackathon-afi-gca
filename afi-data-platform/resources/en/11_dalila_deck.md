---
language: en (structured extraction; data rows stay in their original language)
document: DALILA deck — extraction
source: "Chatbot Dalila/Dalila use case 1/DALILA.pptx"
---

# DALILA deck — functional need, personas and test scenarios

> **Agent name:** AFI calls this agent "Dalila" in its official documents (faithful text below). Our team calls it **Afifa** (use case 1); the internal agent (use case 2) is **Afif**.

**Use:** AFI's brief for Dalila (13 slides + notes). Need N6. Content extracted slide by slide; persona quotes stay in their language.

## The challenge (slide 2)

Design an AI assistant that guides the investor from searching for a plot to filing the application, with reliable information, in their language. Three verbs: **choose** the right plot, **know** the benefits, **succeed** with the procedures. 24/7 on the interactive map, in French, Arabic and English.

## Context (slides 3–4)

- Map V1 beta (afi.e-industrie.gov.tn): one marker per zone, text search, area/price filters, 720 available plots in 47 zones, approximate plans.
- New map (carte.afi.local): plots per zone with legend, search by governorate/zone, advanced filters, auctions, login, favourites, language; Dalila already in the bottom-right corner.
- Pain points: scattered information; unclear benefits (depend on zone and project); complex procedures; language barrier. Consequences: lost time, poor location choices, incomplete files.

## Personas (slide 5) — use as test scenarios

| Persona | Profile | Languages | Need | Typical question |
|---|---|---|---|---|
| Sami | Agri-food manufacturer | FR · AR | ~5,000 m² near a port, to export | « Où m'installer, à quel prix, et en combien de temps ? » |
| Laura | Foreign investor | EN | Compare regions, understand incentives | « Which region gives me the best incentives? » |
| Hédi | Craftsman, small trades | AR | Small plot, limited budget, first application | « ما هي الوثائق المطلوبة لتقديم الطلب؟ » |

## Pillar 1 — Choosing the plot (slides 7–8)

- Describe the project in natural language → matching zones and plots.
- Compare zones: price/m², available area, access (port, motorway, station).
- Know whether a plot is available, reserved or auctioned; understand why it is recommended.
- Criteria: location, area, price/m², infrastructure and amenities (port, airport, motorway, station, gas, fibre, sewerage), availability. Plot stages: available, reserved, allocated, auctioned, not available.
- **Allowed / forbidden activities** per the zone's specification (discharges, nuisances, impact study); warn early and propose another zone.
- **Neighbourhood**: business sector of neighbouring plots (never identity), compatibility (nuisances, hygiene, risks), synergies (suppliers, customers, subcontractors).

Expected answer (template): "Your activity ‹activity› is allowed in zone ‹zone› (specification, art. ‹n›). Plot ‹n› is next to a ‹sector› activity that does not fit well with agri-food: I recommend plot ‹n› instead." Three possible advices: confirm, advise against with reasons, propose another plot/zone.

## Pillar 2 — Benefits (slide 9)

- "Up to 85 % State subsidies" (figure from the AFI visual — check against the texts, do not invent).
- Know whether the zone is regional-development and what that changes; eligible subsidies; effect of aid on the land price; referral to APII, APIA, TIA.
- **Verified rule:** in a regional-development zone, the APII decision amount is paid by the State and **deducted from the land price**.

## Pillar 3 — Procedures and expected dialogue (slide 10)

| Turn | Content |
|---|---|
| Investor | "I want to set up an olive-oil processing unit. I need about 3,000 m² near Sfax." |
| Dalila | 3 matching zones: ‹zone› — ‹price› TND/m², ‹n› plots available… Two are regional-development zones: State aid lowers the land price. Would you like the list of documents? |
| Investor | "Yes. And how long does it take?" |
| Dalila | In regional development: **4 months after the allocation letter** — documents, payment, staking-out, then contract. |

A good answer contains: real plots from the data; current price and availability; applicable benefits; the proposed next step; the source. Items in ‹ › come from the data, never invented.

## Data, requirements and scope (slides 11–13)

- Data: zones & plots; amenities & services; regional indicators; auctions (reserve price, filing dates); zone documents; regulatory sources (AFI, APII, APIA, TIA, SICAD). The public side reads only restricted views: no personal data, contracts or auction winners.
- Non-functional: multilingual (FR, AR RTL, EN); reliability (cited sources, nothing invented); privacy; answer within seconds + degraded mode without AI; mobile first; hand-off to an AFI adviser.
- Does: inform, compare, explain benefits/procedures/timelines, help prepare a complete file, refer. Does not: decide allocation (AFI committees), commit AFI or guarantee a price, disclose personal data, replace official texts.
