import pytest
from pages.cart_page import CartPage
from utils.data_reader import load_json

pytestmark = pytest.mark.order(3)

data = load_json("inventory_data.json")


def test_inventory_shows_all_products(inventory_page):
    assert inventory_page.get_product_names() == data["all_products"]
    assert inventory_page.get_cart_count() == 0


def test_add_and_remove_products_then_verify_cart(inventory_page, driver):
    skip = data["skip_product"]
    to_remove = data["remove_product"]

    to_add = [name for name in inventory_page.get_product_names() if name != skip]
    for name in to_add:
        inventory_page.add_to_cart(name)
    assert inventory_page.get_cart_count() == len(to_add)

    inventory_page.remove_from_cart(to_remove)
    expected_in_cart = [name for name in to_add if name != to_remove]

    assert inventory_page.get_button_text(skip) == "Add to cart"
    assert inventory_page.get_button_text(to_remove) == "Add to cart"
    for name in expected_in_cart:
        assert inventory_page.get_button_text(name) == "Remove"
    assert inventory_page.get_cart_count() == len(expected_in_cart)

    inventory_page.go_to_cart()
    cart_page = CartPage(driver)
    assert cart_page.is_loaded()

    cart_names = cart_page.get_product_names()
    assert cart_page.scroll_to_checkout().is_displayed()

    assert sorted(cart_names) == sorted(expected_in_cart)
    assert skip not in cart_names
    assert to_remove not in cart_names
