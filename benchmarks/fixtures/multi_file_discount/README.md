# Multi-file discount fixture

The failing tests are about `Cart.total` in `src/cart.py`, but the defect is in
`src/pricing.py::apply_discount`, which divides by 10 instead of 100. `src/tax.py` is correct.
The task checks that the agent follows the call chain instead of editing the file named in the
failing test.
