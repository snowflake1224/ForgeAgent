import pytest

from src.paging import page_count, paginate

ITEMS = list(range(1, 11))


def test_first_page_starts_at_first_item() -> None:
    assert paginate(ITEMS, 1, 3) == [1, 2, 3]


def test_last_page_is_partial() -> None:
    assert paginate(ITEMS, 4, 3) == [10]


def test_page_past_the_end_is_empty() -> None:
    assert paginate(ITEMS, 5, 3) == []


def test_rejects_non_positive_page() -> None:
    with pytest.raises(ValueError):
        paginate(ITEMS, 0, 3)


def test_page_count() -> None:
    assert page_count(10, 3) == 4
    assert page_count(0, 3) == 0
