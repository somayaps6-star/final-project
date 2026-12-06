# Project working rules

## Data integrity

- Treat every supplied CSV as read-only, including files under `data/` and `data/raw/` if that folder is added later.
- Write generated data and figures under `notebooks/outputs/` or another explicitly designated output folder. Never overwrite a source file.
- Join training records to fulfilment-center details on `center_id`, then to meal details on `meal_id`.
- Use left joins when enriching training records. Validate dimension keys are unique and confirm a join did not unexpectedly change the row count or the `num_orders` total.
- Print and record the row count immediately after every join or row deletion. For deletions, report both the count before and after, and explain the rule.
- Surface unmatched keys and data-quality issues; do not silently drop records or conceal errors.

## Code and evidence

- Prefer readable, small Python steps, descriptive `snake_case` names, explicit paths, and assertions for data invariants.
- Do not put a numerical finding in a report unless its source is a reproducible notebook cell/output. Identify that notebook evidence next to the finding.
- Describe observed associations as associations. Do not use causal wording such as “causes” unless the analysis design and evidence support a causal conclusion.
- Include a limitations section in every report and distinguish measured results from interpretation.
- Keep analysis scope clear; do not claim findings that the executed notebook has not produced.
