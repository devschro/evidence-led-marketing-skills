# Market Sizing

Build reproducible low/base/high ranges from reachable units and realistic economics. Use top-down estimates as context and a contradiction check, not as the primary calculation.

## Contents

- [Define the market boundary](#define-the-market-boundary)
- [Choose the economic unit](#choose-the-economic-unit)
- [Calculate bottom-up TAM, SAM, and SOM](#calculate-bottom-up-tam-sam-and-som)
- [Build scenarios and sensitivity](#build-scenarios-and-sensitivity)
- [Triangulate without false precision](#triangulate-without-false-precision)
- [Handle common business models](#handle-common-business-models)
- [Produce an auditable sizing model](#produce-an-auditable-sizing-model)
- [Pass the sizing gate](#pass-the-sizing-gate)

## Define the market boundary

State before calculating:

- decision and planning horizon;
- customer/job and inclusion/exclusion criteria;
- geography, language, regulation, industry, company/customer size, and channel;
- product version, capability, integrations, capacity, and price band;
- revenue, units, transactions, seats, spend, GMV, take-rate revenue, payroll, cost savings, or economic value;
- annual, monthly, contract-term, or lifetime time basis;
- nominal currency, exchange-rate date, and inflation basis where relevant;
- source observation dates and as-of date.

Never mix revenue with GMV, customer spend, economic value, or cost savings. Never add incompatible geographies, periods, units, or overlapping segments.

Declare current research mode under `research-evidence-protocol.md`. In offline mode, provide formulas and required inputs; do not invent current market counts, prices, growth rates, or competitor shares.

## Choose the economic unit

Use the unit that directly produces revenue:

```text
qualifying accounts or people
× eligible users/seats/locations/devices/transactions
× annual purchase frequency or retention duration
× realistic net price or take rate
= annual market revenue range
```

Prefer observed net price, realized seats, utilization, purchase frequency, retention, and eligibility. Use list price only when realized price is unavailable, label the assumption, and test discount sensitivity.

Create an assumption register:

| Input | Definition | Low | Base | High | Unit | Period | EVD IDs/source | Type | Confidence |
|---|---|---:|---:|---:|---|---|---|---|---|
| Qualifying units | | | | | | | | fact / estimate / hypothesis | |

Use `null`, not zero, for unknown values. Link every externally sourced input to an `EVD-*` record with geography, observation window, sample/denominator, definition, method, and limitations.

## Calculate bottom-up TAM, SAM, and SOM

Calculate in this order:

### TAM

Define the full theoretical boundary the current product could serve if distribution and capacity were unconstrained. Apply explicit job, geography, regulatory, and capability boundaries. Do not use a broad industry total when only a narrow workflow or spend pool is relevant.

```text
TAM = all qualifying units × eligible usage per unit × realistic annual net revenue per usage unit
```

### SAM

Restrict TAM for actual serviceability:

```text
SAM = TAM units
× language/geography eligibility
× regulatory eligibility
× required integration/capability fit
× price/budget fit
× supported distribution/fulfillment constraints
```

Apply restrictions at the unit level where possible. Avoid multiplying correlated percentages as if independent; model joint eligibility or use scenario bounds.

### SOM

Model reachable capture over a stated horizon from capacity and observed funnel mechanics:

```text
reachable qualified accounts/audience
× contact/impression opportunity
× observed response or visit rate
× qualification/activation rate
× close or purchase rate
× retained/fulfilled capacity
× realized net annual revenue
= SOM over the stated horizon
```

Cap SOM by sales capacity, onboarding, inventory, service, working capital, geography, and channel reach. Never calculate SOM as an arbitrary “1% of TAM.” Never assume competitor share transfers directly to a new entrant.

## Build scenarios and sensitivity

Create low/base/high scenarios from coherent combinations, not cosmetic ±10% bands:

- **Low:** conservative eligible population, realized usage/price, conversion/retention, and capacity supported by evidence or adverse historical cases.
- **Base:** most defensible inputs under present conditions.
- **High:** plausible upside without assuming away constraints; require evidence for each upside input.

Identify the variables with the greatest decision impact. At minimum, test:

- qualifying population and eligibility;
- adoption or purchase frequency;
- net price/discount/take rate;
- conversion and retention;
- capacity and channel reach;
- market growth/decline and seasonality;
- correlated assumptions.

Show one-way sensitivity for key inputs and scenario sensitivity for correlated inputs. Use Monte Carlo only when distributions and dependencies are defensible; do not use simulation to disguise guesses.

Report the break-even value for the most uncertain driver when relevant:

```text
required customers = fixed incremental cost ÷ contribution margin per retained customer
required reachable units = required customers ÷ observed end-to-end conversion
```

## Triangulate without false precision

Use at least one independent top-down or supply-side check when available:

- official population, business, employment, household, or expenditure data;
- disclosed company filings or industry unit counts;
- transparent analyst estimates;
- observed competitor/customer counts, transaction capacity, procurement, or current spend;
- first-party pipeline, conversion, retention, and revenue.

Normalize every comparison to the same definition, geography, period, unit, and currency. Explain divergence:

- boundary mismatch;
- revenue versus GMV/spend/value;
- wholesale versus retail;
- duplicate units or multi-product revenue;
- different observation years or exchange rates;
- formal versus informal activity;
- adoption, eligibility, or capacity assumptions;
- opaque methodology.

Do not average incompatible estimates. Prefer the estimate with the best directness, transparent method, scope match, and observation date. Keep the other as counterevidence or a bound.

Treat a published market forecast as one modeled source, not fact. Report its base year, forecast horizon, definition, method transparency, and sponsor/incentive.

## Handle common business models

Use the closest auditable formula:

| Model | Bottom-up basis |
|---|---|
| B2B SaaS | qualifying accounts × eligible seats/account × realized annual net price/seat |
| Usage-based SaaS/API | qualifying accounts × eligible annual events × realized net price/event |
| Consumer subscription | reachable eligible people × paid adoption × retained months × net monthly price |
| E-commerce/CPG | eligible buyers × annual purchase frequency × units/order × net revenue/unit |
| Marketplace | transacting supply or demand × transactions × average order value × take rate; report GMV and revenue separately |
| Local service | serviceable households/businesses × incidence/frequency × net ticket, capped by appointment/labor capacity |
| Enterprise service | target accounts × feasible wins/year × annual contract value, capped by sales and delivery capacity |
| Hardware | eligible buyers × replacement cycle-adjusted annual purchases × net revenue/unit, capped by production/inventory |
| Open source/dev tool | eligible active teams/projects × paid-conversion path × realized account/usage revenue |

Avoid double-counting people across devices, accounts across subsidiaries, seats across overlapping roles, or both marketplace sides. For two-sided markets, size each side and model the liquidity bottleneck; revenue follows matched transactions, not the larger side alone.

## Produce an auditable sizing model

Report:

1. decision, as-of date, research mode, boundary, horizon, currency, and unit;
2. formula tree for TAM, SAM, and SOM;
3. assumption register with low/base/high inputs and `EVD-*` IDs;
4. calculations with units shown at every step;
5. capacity and feasibility caps;
6. top-down triangulation and reconciliation;
7. sensitivity, break-even, and highest-leverage unknowns;
8. low/base/high results without excessive significant digits;
9. limitations, counterevidence, confidence, and refresh date;
10. smallest research or experiment that would narrow the range.

Use ranges appropriate to uncertainty. Round outputs rather than imply precision unsupported by inputs. State whether the range is addressable revenue, obtainable revenue, GMV, spend, or economic value in every table and chart.

## Pass the sizing gate

- [ ] Define segment, job, geography, period, currency, product boundary, and revenue unit.
- [ ] Calculate bottom-up before relying on a market-report total.
- [ ] Separate TAM, SAM, and capacity/reach-based SOM.
- [ ] Never use “1% of TAM” as SOM.
- [ ] Link each material input to current evidence or label it a hypothesis.
- [ ] Show units, formulas, eligibility restrictions, and capacity caps.
- [ ] Produce coherent low/base/high scenarios and key-driver sensitivity.
- [ ] Test correlated assumptions and break-even where relevant.
- [ ] Reconcile top-down divergence without averaging incompatible definitions.
- [ ] Distinguish revenue, GMV, spend, cost savings, and economic value.
- [ ] Report limitations, counterevidence, confidence, and the next input to validate.
