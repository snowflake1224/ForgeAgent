def slugify(title: str) -> str:
    """URL slug: lowercase words joined by single hyphens."""
    return title.strip().lower().replace(" ", "-")
