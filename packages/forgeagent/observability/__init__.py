"""Observability: log lines for timed steps and Prometheus metrics.

`span` times a step and writes one log line when it ends (DEBUG on success, WARNING on failure).
Metrics are plain prometheus_client objects; the API serves them at `GET /metrics`.
"""

from __future__ import annotations

import logging
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from prometheus_client import Counter, Histogram

from forgeagent.config import Settings, get_settings

logger = logging.getLogger("forgeagent")
_logging_ready = False

TASKS_TOTAL = Counter(
    "forgeagent_tasks_total",
    "Total tasks by status",
    ["status", "architecture"],
)
AGENT_FAILURES = Counter(
    "forgeagent_agent_failures_total",
    "Agent step failures",
    ["role"],
)
TOOL_FAILURES = Counter(
    "forgeagent_tool_failures_total",
    "Tool invocation failures",
    ["tool"],
)
MODEL_LATENCY = Histogram(
    "forgeagent_model_latency_seconds",
    "LLM call latency",
    ["provider", "model"],
    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30, 60, 120),
)
EXECUTION_LATENCY = Histogram(
    "forgeagent_execution_latency_seconds",
    "Sandbox / test execution latency",
    ["backend"],
    buckets=(0.1, 0.5, 1, 2, 5, 10, 30, 60, 120, 300),
)
TOKENS_TOTAL = Counter(
    "forgeagent_tokens_total",
    "Tokens consumed",
    ["direction"],
)
RETRIES_TOTAL = Counter(
    "forgeagent_retries_total",
    "Retry attempts",
    ["component"],
)
TEST_FAILURES = Counter(
    "forgeagent_test_failures_total",
    "Test suite failures observed",
)
SANDBOX_FAILURES = Counter(
    "forgeagent_sandbox_failures_total",
    "Sandbox execution failures",
    ["reason"],
)


def setup_observability(settings: Settings | None = None) -> None:
    """Send logs to stderr so CLI JSON output on stdout stays clean."""
    global _logging_ready
    if _logging_ready:
        return
    cfg = settings or get_settings()
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(cfg.log_level.upper())
    logger.propagate = False
    _logging_ready = True


@contextmanager
def span(
    name: str,
    *,
    attributes: dict[str, Any] | None = None,
    record_exception: bool = True,
) -> Iterator[None]:
    """Time a step and log it as `name key=value ... duration_ms=N`."""
    fields = " ".join(f"{k}={v}" for k, v in (attributes or {}).items() if v is not None)
    start = time.perf_counter()
    try:
        yield
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        if record_exception:
            logger.warning(
                "%s %s status=error duration_ms=%.1f error=%s: %s",
                name,
                fields,
                duration_ms,
                type(exc).__name__,
                exc,
            )
        raise
    else:
        logger.debug(
            "%s %s status=ok duration_ms=%.1f", name, fields, (time.perf_counter() - start) * 1000
        )


@contextmanager
def timed_histogram(histogram: Histogram, *label_values: str) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        histogram.labels(*label_values).observe(time.perf_counter() - start)
