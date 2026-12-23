import pytest

from src.duration import parse_duration


def test_hours_and_minutes() -> None:
    assert parse_duration("1h30m") == 5400


def test_seconds() -> None:
    assert parse_duration("45s") == 45
    assert parse_duration("1h2m3s") == 3723


def test_case_and_whitespace_are_ignored() -> None:
    assert parse_duration(" 2M ") == 120


@pytest.mark.parametrize("bad", ["", "   ", "5x", "1h junk", "h"])
def test_invalid_input_raises(bad: str) -> None:
    with pytest.raises(ValueError):
        parse_duration(bad)
