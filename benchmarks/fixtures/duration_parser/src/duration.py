import re

UNIT_SECONDS = {"h": 3600, "m": 60}


def parse_duration(text: str) -> int:
    """Parse durations such as "1h30m" or "45s" into seconds."""
    total = 0
    for amount, unit in re.findall(r"(\d+)([a-z])", text.strip().lower()):
        if unit in UNIT_SECONDS:
            total += int(amount) * UNIT_SECONDS[unit]
    return total
