import logging

import pytest

from forgeagent.observability import TASKS_TOTAL, span


def test_span_logs_duration_for_a_successful_step(caplog: pytest.LogCaptureFixture) -> None:
    logging.getLogger("forgeagent").propagate = True
    caplog.set_level(logging.DEBUG, logger="forgeagent")
    with span("unit.step", attributes={"run.id": "r1", "skipped": None}):
        pass
    assert "unit.step run.id=r1 status=ok duration_ms=" in caplog.text
    assert "skipped" not in caplog.text


def test_span_logs_and_reraises_errors(caplog: pytest.LogCaptureFixture) -> None:
    logging.getLogger("forgeagent").propagate = True
    caplog.set_level(logging.WARNING, logger="forgeagent")
    with pytest.raises(RuntimeError, match="boom"), span("unit.fail"):
        raise RuntimeError("boom")
    assert "unit.fail" in caplog.text
    assert "status=error" in caplog.text
    assert "RuntimeError: boom" in caplog.text


def test_task_counter_is_registered() -> None:
    counter = TASKS_TOTAL.labels(status="completed", architecture="A_single_agent")
    before = counter._value.get()
    counter.inc()
    assert counter._value.get() == before + 1
