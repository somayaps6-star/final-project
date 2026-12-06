# A/B Test Analysis: Promotion Observations

**Status:** Investigate / no ship decision

**Hypothesis:** Enabling the email-promotion or homepage-featured flag is expected to increase `num_orders`.

**Duration:** 145 observed week indices. The file provides a week index, not calendar dates, so 1-2 full business cycles cannot be verified.

**Sample:** 456,548 data rows; 2,830 matched center-meal pairs for email promotion; 2,928 matched pairs for homepage featuring.

## Results

| Metric | Control | Variant | Lift | Difference | 95% CI | p-value | Holm p-value | Significant? |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Email promotion | 237.45 | 629.34 | +165.0% | +391.89 | 371.14 to 412.64 | 4.5e-245 | 9e-245 | Yes, exploratory |
| Homepage featured | 233.61 | 589.96 | +152.5% | +356.35 | 337.00 to 375.71 | 2.3e-236 | 2.3e-236 | Yes, exploratory |

## Test setup validation

- **Randomization:** No evidence or documentation of randomized assignment is present. These are observational exposure flags, not validated A/B variants.
- **Traffic split:** Email promotion is present in 37,050 rows and absent in 419,498 rows; homepage featuring is present in 49,855 rows and absent in 406,693 rows.
- **Sample ratio mismatch:** Not applicable because no assigned experiment, target split, or experiment ID is available.
- **Duration and novelty:** 145 week indices are available, but calendar dates and a defined washout period are unavailable.
- **Sample size / power:** The test is not a prospective experiment and no MDE was specified. Observed paired samples are large, but retrospective statistical power does not establish a causal effect.

## Guardrail metrics

| Guardrail candidate | Control | Variant | Finding |
|---|---:|---:|---|
| Mean discount rate, email | 4.11% | 23.98% | Exposure is confounded with substantially higher discounts. |
| Mean discount rate, homepage | 4.37% | 16.69% | Exposure is confounded with substantially higher discounts. |
| Discount-order association | - | - | Spearman rho = -0.041 across center-meal averages. |
| Contribution margin / net revenue | Not available | Not available | Cannot assess profitability or revenue guardrails. |
| Wastage / stockout / load | Not available | Not available | Cannot assess operational guardrails. |

## Interpretation

- Both comparisons show positive and statistically strong paired differences, but this is **not a ship decision**.
- Email promotion: +391.89 mean orders (165.0% relative lift), with 95% CI 371.14 to 412.64.
- Homepage featured: +356.35 mean orders (152.5% relative lift), with 95% CI 337.00 to 375.71.
- The observed lifts may reflect targeting, prices, discounts, week effects, simultaneous promotion, meal availability, or center characteristics.
- Holm correction controls for the two paired tests but does not correct for confounding or clustered observations.

## Recommendation

**Investigate, then run a randomized controlled test.** Do not roll out based on the current notebook comparisons alone.

## Next steps

1. Define one primary metric (`num_orders` or revenue) and one minimum detectable effect before the experiment.
2. Randomize eligible center-meal units or users by a stable experiment key with no overlapping variants.
3. Record assignment, target allocation, start/end timestamps, and all offer combinations.
4. Pre-register guardrails: contribution margin, net revenue, refunds/cancellations, stockouts, wastage, and customer exposure.
5. Run for at least 1-2 full business cycles, check SRM, and use a clustered/time-aware model.

**Source:** [demand_analysis.ipynb](./demand_analysis.ipynb) and [demand_questions.ipynb](./demand_questions.ipynb). Calculations reproduced by [ab_test_analysis.py](./ab_test_analysis.py).
