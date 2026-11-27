---
language: en (full translation of the Arabic original)
document: Late-delivery penalties — rule applied by AFI
source: "Cycle de vie des marchés publics/غرامات التأخير.docx"
---

# Late-delivery penalties

**When it applies:**

- When the contract as a whole is late.
- When part of the works covered by the contract is late.

**Rule:** the service provider (contractor or design office) is liable to a late penalty equal to a rate set in the contract, applied to the contract amount excluding VAT, for each day of delay (1/600, 1/1000, 1/400, …). The total late penalties may not exceed **5 %** of the final contract amount excluding VAT.

These penalties apply **without prior formal notice** or any other step. Applying them does not prevent AFI from claiming damages for the harm caused by the delay or by other breaches of contract, and AFI keeps its right to terminate the contract.

## Formula (for the rules engine)

```
penalty = min( daily_rate × contract_amount_excl_VAT × days_late ,
               0.05 × final_contract_amount_excl_VAT )
```

- `daily_rate`: read from the contract (e.g. 1/1000); no default value.
- Delay on part of the works: base = amount of that part, if the contract says so (check the CCAP).
- The result is **indicative** and needs human validation (BF14).
