import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config.config import BASE_URL, TIMEOUT


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, TIMEOUT)
        self.step_delay = getattr(driver, "step_delay", 0)

    def pause(self):
        if self.step_delay:
            time.sleep(self.step_delay)

    def open(self, path=""):
        self.driver.get(BASE_URL + path)
        self.pause()

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()
        self.pause()

    def type(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)
        self.pause()

    def get_text(self, locator):
        return self.find(locator).text

    def scroll_into_view(self, element):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )
        self.pause()

    def scroll_to_bottom(self):
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        self.pause()

    def is_visible(self, locator):
        try:
            self.find(locator)
            return True
        except Exception:
            return False
