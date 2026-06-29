from playwright.sync_api import Page
from python_framework.helpers.logger import logger

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate_to(self, url: str) -> None:
        logger.info(f"Navigating to URL: {url}")
        self.page.goto(url)

    def click(self, selector: str) -> None:
        logger.info(f"Clicking element: '{selector}'")
        self.page.click(selector)

    def type(self, selector: str, text: str, delay: int = 0) -> None:
        logger.info(f"Typing text into element '{selector}' (delay={delay}ms)")
        self.page.fill(selector, text)

    def get_text(self, selector: str) -> str:
        text = self.page.text_content(selector)
        text_str = text.strip() if text else ""
        logger.debug(f"Retrieved text from '{selector}': '{text_str}'")
        return text_str

    def is_visible(self, selector: str) -> bool:
        visible = self.page.is_visible(selector)
        logger.debug(f"Element '{selector}' visibility: {visible}")
        return visible

    def wait_for_selector(self, selector: str, state: str = "visible", timeout: float = None) -> None:
        logger.debug(f"Waiting for element '{selector}' to be in state: '{state}'")
        self.page.wait_for_selector(selector, state=state, timeout=timeout)

    def hover(self, selector: str) -> None:
        logger.info(f"Hovering over element: '{selector}'")
        self.page.hover(selector)

    def select_option(self, selector: str, value: str) -> None:
        logger.info(f"Selecting option '{value}' in element '{selector}'")
        self.page.select_option(selector, value=value)

    def drag_and_drop(self, source_selector: str, target_selector: str) -> None:
        logger.info(f"Dragging from '{source_selector}' and dropping on '{target_selector}'")
        self.page.drag_and_drop(source_selector, target_selector)
