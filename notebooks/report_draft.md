# Sufra Express — Data preparation report draft

> This draft covers the data-preparation step only. Complete analysis findings and recommendations after running the corresponding analysis cells; do not infer them from this draft.

## Data preparation

The notebook reports 456,548 training rows before joining and 456,548 rows after the `center_id` join and after the `meal_id` join. It reports no unmatched keys for either join. The `num_orders` total is 119,557,485 before the joins and remains 119,557,485 after each join. The training table was enriched with fulfilment-center attributes using a left join on `center_id`, followed by meal attributes using a left join on `meal_id`.

**Evidence:** these figures are the saved output of the **Join and row-count audit** code cell in [data_preparation.ipynb](./data_preparation.ipynb). Re-run the notebook top to bottom to reproduce them. Do not add numerical claims unless the executed notebook output supports them.

## Analysis findings

Not completed in this draft. Add a finding only after its analysis has been run in the notebook. For every numerical statement, record the supporting notebook section/cell and the exact measure. Distinguish observed association from causal evidence.

## Recommendations

Not completed in this draft. Add recommendations only when supported by a documented notebook result and state a measurable indicator for evaluating each recommendation.

## Limitations

- The project brief describes `week` as an index, not a real calendar date.
- The project brief states that city identifiers are anonymized.
- These observational data can describe patterns and associations; without an appropriate causal design, they do not prove that a promotion, price, or center characteristic caused a demand change.
- This draft documents data preparation only; conclusions about the analysis questions are not yet available.

**Project-brief source:** `المشروع النهائي.pdf` in the `FinalProject` folder.  
**Data-preparation evidence:** [data_preparation.ipynb](./data_preparation.ipynb).
