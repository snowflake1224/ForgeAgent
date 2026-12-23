# Slugify regression fixture

`src/text.py::slugify` keeps punctuation and repeated separators. Three tests already pass. The
obvious fix, an ASCII-only pattern such as `[^a-z0-9]+`, also strips `é` and breaks the passing
non-ASCII test, so the task checks that the agent keeps existing behaviour while fixing the bug.
