from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "/cart.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    CART_ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    CHECKOUT_BUTTON = (By.CSS_SELECTOR, "[data-test='checkout']")

    def is_loaded(self):
        return self.PATH in self.driver.current_url and self.get_text(self.TITLE) == "Your Cart"

    def get_product_names(self):
        self.find(self.TITLE)
        names = []
        for item in self.driver.find_elements(*self.CART_ITEMS):
            self.scroll_into_view(item)
            names.append(item.find_element(*self.ITEM_NAME).text)
        return names

    def scroll_to_checkout(self):
        self.scroll_to_bottom()
        return self.find(self.CHECKOUT_BUTTON)

    def click_checkout(self):
        self.scroll_to_bottom()
        self.click(self.CHECKOUT_BUTTON)
