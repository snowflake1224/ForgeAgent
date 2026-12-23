# Pagination off-by-one fixture

`src/paging.py::paginate` treats the 1-based page number as 0-based, so page 1 skips the first
page of results. `page_count` is correct and its test already passes; a fix should not touch it.
