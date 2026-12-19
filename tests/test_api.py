from pathlib import Path

from fastapi.testclient import TestClient

from forgeagent.api.app import app
from forgeagent.config import Settings
from forgeagent.storage import Store


def _client_for(store: Store, settings: Settings):  # type: ignore[no-untyped-def]
    original_store = app.state.store
    original_settings = app.state.settings
    app.state.store = store
    app.state.settings = settings
    return original_store, original_settings


def test_health_and_create_task(tmp_path: Path, store: Store, store_settings: Settings) -> None:
    original = _client_for(store, store_settings)
    try:
        with TestClient(app) as client:
            health = client.get("/health")
            created = client.post(
                "/tasks",
                json={
                    "title": "Inspect repository",
                    "body": "Create a persisted task.",
                    "workspace_path": str(tmp_path),
                    "architecture": "A_single_agent",
                },
            )
    finally:
        app.state.store, app.state.settings = original

    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert created.status_code == 201
    assert created.json()["issue"]["title"] == "Inspect repository"
    assert store.get_task(created.json()["task_id"]) is not None


def test_prometheus_metrics_are_served(store: Store, store_settings: Settings) -> None:
    original = _client_for(store, store_settings)
    try:
        with TestClient(app) as client:
            response = client.get("/metrics/")
    finally:
        app.state.store, app.state.settings = original

    assert response.status_code == 200
    assert "forgeagent_tasks_total" in response.text


def test_unknown_run_is_404(store: Store, store_settings: Settings) -> None:
    original = _client_for(store, store_settings)
    try:
        with TestClient(app) as client:
            response = client.get("/runs/does-not-exist")
    finally:
        app.state.store, app.state.settings = original

    assert response.status_code == 404
