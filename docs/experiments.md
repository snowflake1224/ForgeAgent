# Experiments

ForgeAgent experiments are evidence artifacts, not marketing claims. Every
experiment should start from a versioned benchmark config and produce an
immutable `result.json` plus `report.md`.

## Recommended procedure

1. Pin repository revisions and the sandbox image.
2. Use identical tasks, commands, budgets, provider, and model across variants.
3. Run enough repetitions to characterize variance for nondeterministic models.
4. Preserve failures and timeouts rather than dropping them.
5. Compare completion, acceptance, regressions, cost, latency, and failure categories.
6. Inspect patches and test validity before interpreting aggregate rates.

The included `smoke_calc.yaml` is deterministic with the mock provider. It
checks that all four architecture paths can copy a fixture, repair code, execute
tests, and emit reports. It is intentionally too small to support conclusions
about real-world performance.

`fixture_suite.yaml` runs five tasks:

| Task | What it tests |
|---|---|
| `calc_bug` | One-token fix (the only pattern the mock provider repairs) |
| `pagination_off_by_one` | Off-by-one in a 1-based page calculation; a correct sibling function must stay unchanged |
| `multi_file_discount` | The failing test is about `cart.py`, but the defect is in `pricing.py` |
| `duration_parser` | Missing unit and missing input validation; needs a small redesign of the loop |
| `slugify_regression` | The obvious ASCII-only fix breaks a passing non-ASCII test |

With the mock provider it should report a completion rate of 0.2 for every
architecture. Any other result with `mock` means the harness is miscounting.
Run it with a real provider, and with several repetitions, before comparing
architectures.

Artifacts are stored at `artifacts/experiments/<experiment-id>/`. Use the CLI
comparison command with either experiment IDs, directories, or result files.
Only values in generated artifacts should be quoted as run results.
