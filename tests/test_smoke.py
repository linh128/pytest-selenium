import pytest
from config.config import BASE_URL

pytestmark = pytest.mark.order(1)


def test_open_site(driver):
    driver.get(BASE_URL)
    assert "Swag Labs" in driver.title
