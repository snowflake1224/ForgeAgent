from src.text import slugify


def test_already_slugged_text_is_unchanged() -> None:
    assert slugify("already-slugged") == "already-slugged"


def test_outer_whitespace_is_trimmed() -> None:
    assert slugify("  trim me  ") == "trim-me"


def test_non_ascii_letters_are_kept() -> None:
    assert slugify("Café Menu") == "café-menu"


def test_punctuation_and_repeated_separators_collapse() -> None:
    assert slugify("Hello,  World!") == "hello-world"
    assert slugify("a -- b") == "a-b"
