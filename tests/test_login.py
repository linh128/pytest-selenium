import pytest
from pages.login_page import LoginPage
from utils.data_reader import load_json

pytestmark = pytest.mark.order(2)

invalid_logins = load_json("login_data.json")["invalid_logins"]


def test_login_success(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login("standard_user", "secret_sauce")

    assert "inventory" in driver.current_url


@pytest.mark.parametrize(
    "case",
    invalid_logins,
    ids=[c["id"] for c in invalid_logins],
)
def test_login_invalid(driver, case):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(case["username"], case["password"])

    assert case["expected_error"] in login_page.get_error_message()
