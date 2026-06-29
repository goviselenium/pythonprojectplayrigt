from playwright.sync_api import Page
from python_framework.pages.base_page import BasePage
from python_framework.helpers.logger import logger

class SecurePage(BasePage):
    LOGOUT_BUTTON_SELECTOR = "a[href*='logout']"
    SUCCESS_HEADER_SELECTOR = "h1"
    FLASH_MESSAGE_SELECTOR = "#flash"

    def __init__(self, page: Page):
        super().__init__(page)

    def is_logout_button_visible(self) -> bool:
        try:
            self.wait_for_selector(self.LOGOUT_BUTTON_SELECTOR, state="visible", timeout=5000)
            return True
        except Exception as e:
            logger.debug(f"Logout button is not visible: {e}")
            return False

    def logout(self) -> None:
        logger.info("Logging out from secure area")
        self.click(self.LOGOUT_BUTTON_SELECTOR)

    def get_success_header(self) -> str:
        try:
            self.wait_for_selector(self.SUCCESS_HEADER_SELECTOR, state="visible", timeout=5000)
            return self.get_text(self.SUCCESS_HEADER_SELECTOR)
        except Exception as e:
            logger.debug(f"Success header did not load: {e}")
            return ""

    def get_flash_message(self) -> str:
        try:
            self.wait_for_selector(self.FLASH_MESSAGE_SELECTOR, state="visible", timeout=5000)
            return self.get_text(self.FLASH_MESSAGE_SELECTOR)
        except Exception as e:
            logger.debug(f"Secure area flash message did not load: {e}")
            return ""
