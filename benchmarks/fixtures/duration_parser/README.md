# Duration parser fixture

`src/duration.py::parse_duration` has two gaps: it ignores the `s` unit, and it silently returns 0
for empty or malformed input instead of raising `ValueError`. Fixing it needs a small redesign of
the parsing loop (the whole string must be consumed), not a one-token change.
