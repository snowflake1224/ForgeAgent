import pytest
from sqlalchemy.exc import IntegrityError

from forgeagent.config import Settings
from forgeagent.domain import IssueSpec, RepoSpec, TaskSpec
from forgeagent.storage import Store


def _task(title: str = "Fix bug") -> TaskSpec:
    return TaskSpec(issue=IssueSpec(title=title, body="details"), repo=RepoSpec(path="."))


def test_task_round_trip(store: Store) -> None:
    task = store.create_task(_task())
    loaded = store.get_task(task.task_id)
    assert loaded is not None
    assert loaded.issue.title == "Fix bug"
    assert [t.task_id for t in store.list_tasks()] == [task.task_id]


def test_duplicate_task_id_is_rejected(store: Store) -> None:
    task = store.create_task(_task())
    with pytest.raises(IntegrityError):
        store.create_task(task)


def test_benchmark_result_round_trip(store: Store) -> None:
    store.save_benchmark_result("exp-1", {"pass_rate": 1.0})
    assert store.list_benchmark_runs() == ["exp-1"]
    assert store.get_benchmark_result("exp-1") == {"pass_rate": 1.0}
    assert store.get_benchmark_result("missing") is None


def test_only_postgres_is_accepted(tmp_path) -> None:  # type: ignore[no-untyped-def]
    settings = Settings(env="test", database_url="sqlite:///:memory:", data_dir=tmp_path)
    with pytest.raises(ValueError, match="PostgreSQL"):
        Store(settings)
