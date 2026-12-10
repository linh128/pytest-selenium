from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    INVENTORY_ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_BUTTON = (By.CSS_SELECTOR, "button.btn_inventory")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")

    def is_loaded(self):
        return self.PATH in self.driver.current_url and self.get_text(self.TITLE) == "Products"

    def _get_items(self):
        return self.wait.until(EC.visibility_of_all_elements_located(self.INVENTORY_ITEMS))

    def get_product_names(self):
        return [item.find_element(*self.ITEM_NAME).text for item in self._get_items()]

    def _find_item(self, product_name):
        for item in self._get_items():
            if item.find_element(*self.ITEM_NAME).text == product_name:
                return item
        raise ValueError(f"Không tìm thấy sản phẩm: {product_name}")

    def get_button_text(self, product_name):
        return self._find_item(product_name).find_element(*self.ITEM_BUTTON).text

    def _click_item_button(self, product_name, expected_text):
        item = self._find_item(product_name)
        button = item.find_element(*self.ITEM_BUTTON)
        if button.text != expected_text:
            raise AssertionError(
                f"Nút của '{product_name}' là '{button.text}', mong đợi '{expected_text}'"
            )
        self.scroll_into_view(button)
        button.click()
        self.wait.until(
            lambda d: self._find_item(product_name).find_element(*self.ITEM_BUTTON).text
            != expected_text
        )
        self.pause()

    def add_to_cart(self, product_name):
        self._click_item_button(product_name, "Add to cart")

    def remove_from_cart(self, product_name):
        self._click_item_button(product_name, "Remove")

    def get_cart_count(self):
        badges = self.driver.find_elements(*self.CART_BADGE)
        return int(badges[0].text) if badges else 0

    def go_to_cart(self):
        self.click(self.CART_LINK)
