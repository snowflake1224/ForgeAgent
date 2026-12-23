def paginate(items: list, page: int, size: int) -> list:
    """Return the items on a 1-based page of the given size."""
    if page < 1 or size < 1:
        raise ValueError("page and size must be positive")
    start = page * size
    return items[start : start + size]


def page_count(total: int, size: int) -> int:
    """Number of pages needed to show `total` items."""
    if size < 1:
        raise ValueError("size must be positive")
    return (total + size - 1) // size
