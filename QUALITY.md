# Internal acceptance rubric

Each check carries ten points and has a reproducible artifact.

| Criterion | Evidence |
|---|---|
| Immutable sources and permissions | Weekly commit identities, original-file hashes, target blob verification and model-specific CC BY attribution |
| Correct vintage semantics | Post-July-2025 release dates, archived first release, 14-, 35- and 56-day cutoffs and right censoring |
| Fair comparison | Exact state, target, issue and horizon match, common complete ordered 23-quantile distributions, explicit ties |
| Time and data auditing | As-of ledger with publication dates, missing submissions, duplicate conflicts and release ages |
| Probabilistic scoring | Quantile-loss implementation and independent central interval WIS for every reported forecast score |
| Calibration | Empirical 50%, 80% and 95% coverage and signed median error on identical cases |
| Ranking stability | Case-level reversals, state/horizon mean WIS, all three pairwise comparisons and distinct target-week denominators |
| Uncertainty | Reference-week block bootstrap, four-week primary block and two- and eight-week sensitivities |
| Practical replay | Single-case CLI, decision memo and accessible figure with numeric labels |
| Reproduction | Generated ledgers and summaries re-evaluated from compact source extracts, plus version and clean rebuild CI |
