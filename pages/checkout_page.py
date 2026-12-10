from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class CheckoutInfoPage(BasePage):
    PATH = "/checkout-step-one.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    FIRST_NAME_INPUT = (By.CSS_SELECTOR, "[data-test='firstName']")
    LAST_NAME_INPUT = (By.CSS_SELECTOR, "[data-test='lastName']")
    POSTAL_CODE_INPUT = (By.CSS_SELECTOR, "[data-test='postalCode']")
    CONTINUE_BUTTON = (By.CSS_SELECTOR, "[data-test='continue']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def is_loaded(self):
        return (
            self.PATH in self.driver.current_url
            and self.get_text(self.TITLE) == "Checkout: Your Information"
        )

    def fill_info(self, first_name, last_name, postal_code):
        self.type(self.FIRST_NAME_INPUT, first_name)
        self.type(self.LAST_NAME_INPUT, last_name)
        self.type(self.POSTAL_CODE_INPUT, postal_code)

    def get_input_values(self):
        return {
            "first_name": self.find(self.FIRST_NAME_INPUT).get_attribute("value"),
            "last_name": self.find(self.LAST_NAME_INPUT).get_attribute("value"),
            "postal_code": self.find(self.POSTAL_CODE_INPUT).get_attribute("value"),
        }

    def click_continue(self):
        self.click(self.CONTINUE_BUTTON)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)


class CheckoutOverviewPage(BasePage):
    PATH = "/checkout-step-two.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    ITEM_QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    PAYMENT_INFO = (By.CSS_SELECTOR, "[data-test='payment-info-value']")
    SHIPPING_INFO = (By.CSS_SELECTOR, "[data-test='shipping-info-value']")
    SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")
    FINISH_BUTTON = (By.CSS_SELECTOR, "[data-test='finish']")
    CANCEL_BUTTON = (By.CSS_SELECTOR, "[data-test='cancel']")

    def is_loaded(self):
        return (
            self.PATH in self.driver.current_url
            and self.get_text(self.TITLE) == "Checkout: Overview"
        )

    def get_product_names(self):
        return [item["name"] for item in self.get_items()]

    def get_items(self):
        self.find(self.TITLE)
        items = []
        for item in self.driver.find_elements(*self.ITEMS):
            self.scroll_into_view(item)
            items.append({
                "name": item.find_element(*self.ITEM_NAME).text,
                "price": _money(item.find_element(*self.ITEM_PRICE).text),
                "quantity": int(item.find_element(*self.ITEM_QUANTITY).text),
            })
        return items

    def get_payment_info(self):
        return self.get_text(self.PAYMENT_INFO)

    def get_shipping_info(self):
        return self.get_text(self.SHIPPING_INFO)

    def get_subtotal(self):
        return _money(self.get_text(self.SUBTOTAL_LABEL))

    def get_tax(self):
        return _money(self.get_text(self.TAX_LABEL))

    def get_total(self):
        self.scroll_to_bottom()
        return _money(self.get_text(self.TOTAL_LABEL))

    def click_finish(self):
        self.scroll_to_bottom()
        self.click(self.FINISH_BUTTON)

    def click_cancel(self):
        self.scroll_to_bottom()
        self.click(self.CANCEL_BUTTON)


class CheckoutCompletePage(BasePage):
    PATH = "/checkout-complete.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    CHECKMARK_ICON = (By.CSS_SELECTOR, "[data-test='pony-express']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    COMPLETE_TEXT = (By.CSS_SELECTOR, "[data-test='complete-text']")
    BACK_HOME_BUTTON = (By.CSS_SELECTOR, "[data-test='back-to-products']")
    GENERATE_PDF_BUTTON = (By.CSS_SELECTOR, "[data-test='generate-pdf-order']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")

    def is_loaded(self):
        return (
            self.PATH in self.driver.current_url
            and self.get_text(self.TITLE) == "Checkout: Complete!"
        )

    def get_header(self):
        return self.get_text(self.COMPLETE_HEADER)

    def get_text_message(self):
        return self.get_text(self.COMPLETE_TEXT)

    def get_icon_src(self):
        return self.find(self.CHECKMARK_ICON).get_attribute("src")

    def is_icon_loaded(self):
        icon = self.find(self.CHECKMARK_ICON)
        return icon.is_displayed() and self.driver.execute_script(
            "return arguments[0].complete && arguments[0].naturalWidth > 0;", icon
        )

    def get_button(self, name):
        locator = {
            "back_home": self.BACK_HOME_BUTTON,
            "generate_pdf": self.GENERATE_PDF_BUTTON,
        }[name]
        return self.find(locator)

    def get_cart_count(self):
        badges = self.driver.find_elements(*self.CART_BADGE)
        return int(badges[0].text) if badges else 0

    def click_back_home(self):
        self.click(self.BACK_HOME_BUTTON)

    def click_generate_pdf(self):
        self.click(self.GENERATE_PDF_BUTTON)


def _money(text):
    return float(text.split("$")[-1])
