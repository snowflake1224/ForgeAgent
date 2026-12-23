from src.cart import Cart


def test_total_without_discount_includes_tax() -> None:
    cart = Cart()
    cart.add("book", 1000)
    assert cart.total() == 1080


def test_ten_percent_discount_is_applied_before_tax() -> None:
    cart = Cart(discount_percent=10)
    cart.add("book", 1000)
    cart.add("pen", 500)
    assert cart.subtotal() == 1500
    assert cart.total() == 1458


def test_full_discount_is_free() -> None:
    cart = Cart(discount_percent=100)
    cart.add("gift", 2500)
    assert cart.total() == 0
