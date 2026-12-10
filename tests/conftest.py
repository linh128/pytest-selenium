import pytest
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from utils.data_reader import load_json

USER = load_json("inventory_data.json")["user"]


@pytest.fixture
def inventory_page(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(USER["username"], USER["password"])

    page = InventoryPage(driver)
    assert page.is_loaded(), "Không vào được trang Inventory sau khi đăng nhập"
    return page
