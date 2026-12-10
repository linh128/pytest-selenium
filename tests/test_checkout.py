import pytest
from pages.cart_page import CartPage
from pages.checkout_page import (
    CheckoutInfoPage,
    CheckoutOverviewPage,
    CheckoutCompletePage,
)
from pages.inventory_page import InventoryPage
from utils.data_reader import load_json
from utils.file_helper import wait_for_download, read_pdf_text

pytestmark = pytest.mark.order(4)

data = load_json("checkout_data.json")
CUSTOMER = data["customer"]
CART_PRODUCTS = data["cart_products"]
PRICES = data["prices"]
OVERVIEW = data["overview"]
COMPLETE = data["complete"]
PDF = data["pdf"]


@pytest.fixture
def cart_page(inventory_page, driver):
    for name in CART_PRODUCTS:
        inventory_page.add_to_cart(name)
    inventory_page.go_to_cart()

    page = CartPage(driver)
    assert page.is_loaded()
    return page


@pytest.fixture
def overview_page(cart_page, driver):
    cart_page.click_checkout()
    info_page = CheckoutInfoPage(driver)
    info_page.fill_info(
        CUSTOMER["first_name"], CUSTOMER["last_name"], CUSTOMER["postal_code"]
    )
    info_page.click_continue()

    page = CheckoutOverviewPage(driver)
    assert page.is_loaded(), "Không sang được trang Checkout: Overview"
    return page


@pytest.fixture
def complete_page(overview_page, driver):
    overview_page.click_finish()
    page = CheckoutCompletePage(driver)
    assert page.is_loaded(), "Không sang được trang Checkout: Complete!"
    return page


def test_checkout_fill_info_and_continue(cart_page, driver):
    cart_page.click_checkout()
    info_page = CheckoutInfoPage(driver)
    assert info_page.is_loaded(), "Không vào được trang Checkout: Your Information"

    info_page.fill_info(
        CUSTOMER["first_name"], CUSTOMER["last_name"], CUSTOMER["postal_code"]
    )
    assert info_page.get_input_values() == CUSTOMER

    info_page.click_continue()
    overview_page = CheckoutOverviewPage(driver)
    assert overview_page.is_loaded(), "Không sang được trang Checkout: Overview"
    assert sorted(overview_page.get_product_names()) == sorted(CART_PRODUCTS)


def test_checkout_overview(overview_page):
    items = overview_page.get_items()
    assert sorted(i["name"] for i in items) == sorted(CART_PRODUCTS)
    for item in items:
        assert item["price"] == PRICES[item["name"]], f"Sai giá: {item['name']}"
        assert item["quantity"] == 1, f"Sai số lượng: {item['name']}"

    assert overview_page.get_payment_info() == OVERVIEW["payment_info"]
    assert overview_page.get_shipping_info() == OVERVIEW["shipping_info"]

    subtotal = overview_page.get_subtotal()
    assert subtotal == round(sum(i["price"] * i["quantity"] for i in items), 2)
    assert subtotal == OVERVIEW["subtotal"]

    tax = overview_page.get_tax()
    assert tax == round(subtotal * OVERVIEW["tax_rate"], 2)
    assert tax == OVERVIEW["tax"]

    total = overview_page.get_total()
    assert total == round(subtotal + tax, 2)
    assert total == OVERVIEW["total"]


def test_checkout_complete_page(complete_page):
    assert complete_page.get_text(complete_page.TITLE) == COMPLETE["title"]

    assert complete_page.is_icon_loaded(), "Icon checkmark không hiển thị / ảnh bị vỡ"
    assert COMPLETE["icon"] in complete_page.get_icon_src()

    assert complete_page.get_header() == COMPLETE["header"]
    assert complete_page.get_text_message() == COMPLETE["text"]

    for key, label in COMPLETE["buttons"].items():
        button = complete_page.get_button(key)
        assert button.is_displayed() and button.is_enabled(), f"Nút '{label}' không bấm được"
        assert button.text == label

    assert complete_page.get_cart_count() == 0


def test_checkout_back_home(complete_page, driver):
    complete_page.click_back_home()
    inventory_page = InventoryPage(driver)
    assert inventory_page.is_loaded()
    assert inventory_page.get_cart_count() == 0
    for name in CART_PRODUCTS:
        assert inventory_page.get_button_text(name) == "Add to cart"


def test_checkout_generate_pdf_order(complete_page, driver):
    complete_page.click_generate_pdf()
    pdf_file = wait_for_download(driver.download_dir, PDF["file_pattern"])
    assert pdf_file.read_bytes().startswith(b"%PDF"), "File tải về không phải PDF"
    assert complete_page.is_loaded()

    text = read_pdf_text(pdf_file)

    assert PDF["title"] in text

    assert f'{CUSTOMER["first_name"]} {CUSTOMER["last_name"]}' in text
    assert CUSTOMER["postal_code"] in text

    for name in CART_PRODUCTS:
        assert f"{name} ${PRICES[name]:.2f}" in text, f"PDF thiếu sản phẩm: {name}"

    assert f'Item total ${OVERVIEW["subtotal"]:.2f}' in text
    assert f'Tax ${OVERVIEW["tax"]:.2f}' in text
    assert f'Total ${OVERVIEW["total"]:.2f}' in text

    assert PDF["thank_you"] in " ".join(text.split())
