# ForgeAgent

ForgeAgent is an experimental software-engineering agent platform for studying
how orchestration, tools, review, and bounded repair loops affect task outcomes.
It provides four comparable agent architectures, an in-process MCP tool layer,
Docker-oriented execution isolation, and reproducible benchmark reports.

> ForgeAgent is research/development software. Generated patches require human
> review. The local executor is convenient for trusted fixtures but is not a
> security boundary.

## Architecture

![ForgeAgent System Architecture](docs/diagrams/architecture.svg)

> **Colour key:** blue = client or entry point · violet = service or compute · green = database · orange = cache, queue or stream · red = security, policy or failure · cyan = observability · pink dashed = external or third-party · amber = data. Solid arrows are synchronous calls, dashed arrows are async or telemetry, and the numbers follow the main data flow.

**Data flow**

1. A task enters through the Typer CLI, the FastAPI control plane or the BenchmarkRunner.
2. The Orchestrator (variants A to D) enforces iteration, tool-call, token and wall-clock budgets.
3. SkillRuntime runs 11 skill contracts and calls the model backend (Mock, OpenAI-compatible, Anthropic or the Claude Code CLI).
4. Every tool call goes through the MCP registry, which applies JSON Schema validation, a deny-by-default policy, path constraints and secret redaction.
5. The registry exposes repository intelligence (file tree, symbol search, test discovery, token-budget file selection).
6. The registry also exposes the 18 built-in tools (`repo.*`, `fs.*`, `git.*`, `test.*`, `static.*`, `docs.*`, `inspect.*`).
7. Tests run in the Docker sandbox (network off, read-only rootfs, `cap_drop=ALL`, PID/CPU/memory caps) and fail closed unless a trusted local executor is chosen.
8. The Orchestrator saves runs and artifacts (PostgreSQL rows, `report.json`, `patch.diff`).

Step logs and Prometheus metrics are emitted by the Orchestrator (dashed).


Architectures A–D range from one role running the pipeline to specialized
planner, repository-analysis, coding, test, debugging, and review roles.
Every path has explicit iteration, tool-call, token, and wall-clock limits.

![Orchestration Variants A to D](docs/diagrams/orchestration-a-d-flow.svg)

> **How to read it:** green arrows = yes or success, red = no or failure, grey = neutral branch. Rounded pills are start or end states; diamonds are decisions.

**Orchestration flow**

1. The run starts from a `TaskSpec` and an `ExecutionBudget`.
2. Issue analysis and repository analysis run first.
3. Variant D adds a code-search skill; the other variants go straight to implementation.
4. Implementation edits files. If it fails, the run ends as `FAILED`.
5. Test generation and execution run next. If tests exit 0, the review gate is next.
6. If tests fail and the repair budget is left, failure diagnosis and a debugging edit run, then the tests run again; with no budget left the run ends as `FAILED`.
7. Variants C and D send the patch to review; a rejected patch ends as `FAILED`. An approved patch (or any other variant) goes to final validation and git commit prep.
8. The run ends with an execution report, trace, tool calls and diff.


Deep-dive docs:
- [Architecture](docs/architecture.md) & [Low-Level Design](docs/low-level-design.md)
- [Engineering FAQ](docs/engineering-faq.md)
- [MCP Tools](docs/mcp.md) & [Agent Skills](docs/agent-skills.md)
- [Security](docs/security.md), [Evaluation](docs/evaluation.md), and [Experiments](docs/experiments.md)

## MCP and skills

Tools are registered with JSON Schema inputs and invoked through policy,
validation, timeout, and redaction checks. Built-ins cover repository search,
bounded file access, git inspection, tests, and static inspection. Agent logic
uses eleven named skills rather than calling ad-hoc functions. See
[MCP](docs/mcp.md) and [agent skills](docs/agent-skills.md).

## Install

Python 3.12+ and `uv` are recommended:

```bash
uv sync --extra dev
```

Start PostgreSQL (the only supported database, on port 55434):

```bash
docker compose -f infra/docker-compose.yml up -d postgres
```

Copy `.env.example` to `.env`. Offline local development defaults can be set
explicitly:

```text
FORGE_LLM_PROVIDER=mock
FORGE_SANDBOX_BACKEND=local
FORGE_TOOL_POLICY_DEFAULT=allow
```

Production-like runs default to the model coding backend and a fail-closed
Docker executor. To delegate implementation to an installed Claude Code CLI:

```text
FORGE_CODING_BACKEND=claude_code
FORGE_CLAUDE_CODE_ENABLED=true
```

## Local run

Run the API (interactive docs at `http://localhost:8000/docs`, Prometheus metrics at `/metrics`):

```bash
uv run uvicorn forgeagent.api.app:app --reload
```

Run one workspace task:

```bash
uv run forge task run . --title "Fix failing tests" \
  --architecture D_specialized_multi_agent
```

## Benchmark

The smoke benchmark starts from an intentionally broken calculator fixture and
runs all four architectures in isolated copies:

```bash
uv run forge benchmark run benchmarks/configs/smoke_calc.yaml
```

Each real invocation writes `result.json` and `report.md` beneath
`artifacts/experiments/<experiment-id>/`. Reported values are measured from
actual runs; this README intentionally contains no claimed benchmark numbers.
The repository includes a tracked
[actual smoke report](docs/examples/smoke-report-2026-08-30.md) generated by
the command above. Full local JSON reports and traces remain under ignored
`artifacts/` and `runs/` directories.

`benchmarks/configs/fixture_suite.yaml` adds four more repair tasks of different
shapes: an off-by-one, a bug one call away from the failing test, a parser that
needs a small redesign, and a fix that can break a passing test. Every fixture
was checked to fail before a reference fix and pass after it. The mock provider
only repairs the calculator, so with `mock` the suite resolves 1 of 5 tasks per
architecture and reports the other 4 as implementation failures
([report](docs/examples/fixture-suite-report-2026-12-23.md)). Comparing the
architectures needs a real model provider.
See [evaluation](docs/evaluation.md) and [experiments](docs/experiments.md).

## Sandbox and security

Docker is the intended boundary for untrusted repository code, with memory,
CPU, PID, timeout, read-only-root, capability-drop, no-new-privileges, and
network controls. Missing Docker fails closed by default; host fallback requires
an explicit opt-in. Local execution runs directly on the host and must only be
used with trusted code. Tool policy defaults to deny,
paths are constrained beneath a workspace root, and known secret patterns are
redacted. Review [security guidance](docs/security.md) before production use.

## Observability

Each task, agent, model, MCP, and execution step writes one timed log line to
stderr (set `FORGE_LOG_LEVEL=DEBUG` to see successful steps). Prometheus counters and
histograms cover task outcomes, failures, latency, tokens, and retries, and the
API serves them at `GET /metrics`.

## Limitations

- The model backend applies provider-generated, schema-checked whole-file edits;
  the deterministic mock provider still only repairs curated test patterns.
- The API executes mock runs inline; a production deployment needs a durable queue.
- PostgreSQL requires separate deployment hardening (credentials, backups, TLS).
- The selectable Claude Code backend requires the real installed/authenticated CLI.
- Benchmarks demonstrate plumbing and reproducibility, not general SWE capability.

Additional documentation: [security](docs/security.md),
[Claude Code](docs/claude-code-integration.md), and
[experiment practice](docs/experiments.md).
