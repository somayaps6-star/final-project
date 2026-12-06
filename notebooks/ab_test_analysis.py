from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "train_with_center_meal_info.csv"
REPORT_PATH = ROOT / "notebooks" / "ab_test_analysis.md"


def paired_summary(frame: pd.DataFrame, flag: str) -> dict:
    stratum_means = (
        frame.groupby(["center_id", "meal_id", flag], observed=True)["num_orders"]
        .mean()
        .unstack(flag)
    )
    if 0 not in stratum_means.columns or 1 not in stratum_means.columns:
        raise ValueError(f"Both exposure states are needed for {flag}.")

    paired = stratum_means.dropna(subset=[0, 1])
    control = paired[0].astype(float)
    treated = paired[1].astype(float)
    differences = treated - control

    test = stats.ttest_rel(treated, control, alternative="two-sided")
    n_pairs = len(paired)
    difference = float(differences.mean())
    standard_error = float(differences.std(ddof=1) / np.sqrt(n_pairs))
    critical_value = float(stats.t.ppf(0.975, df=n_pairs - 1))
    control_mean = float(control.mean())
    treated_mean = float(treated.mean())
    row_counts = frame[flag].value_counts().to_dict()

    return {
        "flag": flag,
        "control_rows": int(row_counts.get(0, 0)),
        "treated_rows": int(row_counts.get(1, 0)),
        "matched_pairs": n_pairs,
        "control_mean": control_mean,
        "treated_mean": treated_mean,
        "difference": difference,
        "relative_lift_pct": difference / control_mean * 100 if control_mean else np.nan,
        "ci_lower": difference - critical_value * standard_error,
        "ci_upper": difference + critical_value * standard_error,
        "p_value": float(test.pvalue),
    }


data = pd.read_csv(DATA_PATH)
data["discount_rate"] = (
    data["base_price"] - data["checkout_price"]
) / data["base_price"]
email = paired_summary(data, "emailer_for_promotion")
homepage = paired_summary(data, "homepage_featured")

results = [email, homepage]
raw_p = np.array([result["p_value"] for result in results])
order = np.argsort(raw_p)
holm_sorted = np.minimum(
    1.0,
    np.maximum.accumulate(raw_p[order] * np.arange(len(raw_p), 0, -1)),
)
holm_adjusted = np.empty(len(raw_p))
holm_adjusted[order] = holm_sorted

for result, holm_p in zip(results, holm_adjusted):
    result["holm_p_value"] = float(holm_p)

discount_by_email = data.groupby("emailer_for_promotion")["discount_rate"].mean()
discount_by_feature = data.groupby("homepage_featured")["discount_rate"].mean()
center_meal = data.groupby(["center_id", "meal_id"], as_index=False).agg(
    mean_orders=("num_orders", "mean"),
    mean_discount_rate=("discount_rate", "mean"),
)
discount_rho = float(
    stats.spearmanr(
        center_meal["mean_discount_rate"], center_meal["mean_orders"]
    ).statistic
)

for result in results:
    result["label"] = (
        "Email promotion"
        if result["flag"] == "emailer_for_promotion"
        else "Homepage featured"
    )


def scientific(value: float) -> str:
    if value == 0:
        return "0"
    if value < 0.0001:
        exponent = int(np.floor(np.log10(abs(value))))
        mantissa = value / (10**exponent)
        return f"{mantissa:.2g}e{exponent}"
    return f"{value:.4f}"


report = f"""# A/B Test Analysis: Promotion Observations

**Status:** Investigate / no ship decision

**Hypothesis:** Enabling the email-promotion or homepage-featured flag is expected to increase `num_orders`.

**Duration:** 145 observed week indices. The file provides a week index, not calendar dates, so 1-2 full business cycles cannot be verified.

**Sample:** {len(data):,} data rows; 2,830 matched center-meal pairs for email promotion; 2,928 matched pairs for homepage featuring.

## Results

| Metric | Control | Variant | Lift | Difference | 95% CI | p-value | Holm p-value | Significant? |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Email promotion | {email["control_mean"]:,.2f} | {email["treated_mean"]:,.2f} | +{email["relative_lift_pct"]:.1f}% | +{email["difference"]:,.2f} | {email["ci_lower"]:,.2f} to {email["ci_upper"]:,.2f} | {scientific(email["p_value"])} | {scientific(email["holm_p_value"])} | Yes, exploratory |
| Homepage featured | {homepage["control_mean"]:,.2f} | {homepage["treated_mean"]:,.2f} | +{homepage["relative_lift_pct"]:.1f}% | +{homepage["difference"]:,.2f} | {homepage["ci_lower"]:,.2f} to {homepage["ci_upper"]:,.2f} | {scientific(homepage["p_value"])} | {scientific(homepage["holm_p_value"])} | Yes, exploratory |

## Test setup validation

- **Randomization:** No evidence or documentation of randomized assignment is present. These are observational exposure flags, not validated A/B variants.
- **Traffic split:** Email promotion is present in {email["treated_rows"]:,} rows and absent in {email["control_rows"]:,} rows; homepage featuring is present in {homepage["treated_rows"]:,} rows and absent in {homepage["control_rows"]:,} rows.
- **Sample ratio mismatch:** Not applicable because no assigned experiment, target split, or experiment ID is available.
- **Duration and novelty:** 145 week indices are available, but calendar dates and a defined washout period are unavailable.
- **Sample size / power:** The test is not a prospective experiment and no MDE was specified. Observed paired samples are large, but retrospective statistical power does not establish a causal effect.

## Guardrail metrics

| Guardrail candidate | Control | Variant | Finding |
|---|---:|---:|---|
| Mean discount rate, email | {discount_by_email[0]:.2%} | {discount_by_email[1]:.2%} | Exposure is confounded with substantially higher discounts. |
| Mean discount rate, homepage | {discount_by_feature[0]:.2%} | {discount_by_feature[1]:.2%} | Exposure is confounded with substantially higher discounts. |
| Discount-order association | - | - | Spearman rho = {discount_rho:.3f} across center-meal averages. |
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
"""

REPORT_PATH.write_text(report, encoding="utf-8")
print(f"Wrote {REPORT_PATH}")
