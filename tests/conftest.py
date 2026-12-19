"""Shared fixtures. Storage tests need PostgreSQL:

    docker compose -f infra/docker-compose.yml up -d postgres
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import psycopg
import pytest
from sqlalchemy import text

ADMIN_URL = os.environ.get(
    "FORGE_TEST_ADMIN_URL", "postgresql://forge:forge@localhost:55434/forgeagent"
)
TEST_DB = "forgeagent_test"
TEST_DATABASE_URL = f"postgresql+psycopg://forge:forge@localhost:55434/{TEST_DB}"


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    """A fresh, empty database for this test session."""
    with psycopg.connect(ADMIN_URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
        admin.execute(f"CREATE DATABASE {TEST_DB}")
    yield TEST_DATABASE_URL


@pytest.fixture
def store_settings(database_url: str, tmp_path):  # type: ignore[no-untyped-def]
    from forgeagent.config import Settings

    return Settings(
        env="test",
        database_url=database_url,
        data_dir=tmp_path / "data",
        artifacts_dir=tmp_path / "artifacts",
        runs_dir=tmp_path / "runs",
    )


@pytest.fixture
def store(store_settings):  # type: ignore[no-untyped-def]
    from forgeagent.storage import Store

    instance = Store(store_settings)
    with instance.engine.begin() as conn:
        conn.execute(text("TRUNCATE tasks, runs, benchmark_runs"))
    yield instance
    instance.engine.dispose()
