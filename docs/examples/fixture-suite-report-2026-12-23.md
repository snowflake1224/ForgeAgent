# Fixture suite report (mock provider)

This report comes from an actual local run on 2026-12-23:

```text
FORGE_LLM_PROVIDER=mock
FORGE_CODING_BACKEND=model
FORGE_SANDBOX_BACKEND=local
FORGE_TOOL_POLICY_DEFAULT=allow
python -m forgeagent.cli.main benchmark run benchmarks/configs/fixture_suite.yaml
```

- Experiment: `exp_71e0d0300c64`
- Config: `fixture-suite` v0.1.0
- Model: `mock` / `mock-gpt`
- Architecture × task rows: 20
- Completion rate: 0.200
- Patch acceptance rate: 0.200
- Regression rate: 0.000
- Average iterations: 3.95
- Average tool calls: 12.30
- Invalid tool-call rate: 0.000
- Average wall-clock time: 790.2 ms
- Total mock tokens: 24,497
- Failure categories: `implementation` × 16

| Architecture | Completion | Avg iterations | Avg tool calls | Avg wall-clock (ms) |
|---|---|---|---|---|
| `A_single_agent` | 1 / 5 | 3.6 | 9.2 | 747 |
| `B_planner_coder` | 1 / 5 | 3.6 | 9.2 | 714 |
| `C_planner_coder_reviewer` | 1 / 5 | 3.8 | 9.4 | 759 |
| `D_specialized_multi_agent` | 1 / 5 | 4.8 | 21.4 | 940 |

Every architecture resolved `calc_bug`, the one pattern the mock provider
knows. The other four tasks ended with failing validation and were reported as
implementation failures. This is the expected result: it shows the harness
counts unresolved tasks as failures instead of passing them. It says nothing
about which architecture is better; that needs a real model.

Docker was not used for this run; the trusted local executor was selected
explicitly, as for the smoke report.
