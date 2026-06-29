from playwright.sync_api import Page
from python_framework.pages.base_page import BasePage
from python_framework.helpers.logger import logger

class LoginPage(BasePage):
    USERNAME_SELECTOR = "#username"
    PASSWORD_SELECTOR = "#password"
    SUBMIT_BUTTON_SELECTOR = "button[type='submit']"
    FLASH_MESSAGE_SELECTOR = "#flash"

    def __init__(self, page: Page):
        super().__init__(page)

    def login(self, username: str, password: str) -> None:
        logger.info(f"Attempting login for user: '{username}'")
        self.type(self.USERNAME_SELECTOR, username)
        self.type(self.PASSWORD_SELECTOR, password)
        self.click(self.SUBMIT_BUTTON_SELECTOR)

    def get_flash_message(self) -> str:
        try:
            # Wait up to 5000ms for flash message to become visible, matching C# LoginPage.cs:L29
            self.wait_for_selector(self.FLASH_MESSAGE_SELECTOR, state="visible", timeout=5000)
            return self.get_text(self.FLASH_MESSAGE_SELECTOR)
        except Exception as e:
            logger.debug(f"Flash message did not appear or load: {e}")
            return ""
