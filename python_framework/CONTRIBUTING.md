# Framework Contribution Guidelines

Thank you for contributing to this Playwright Pytest automation framework! Please adhere to the following conventions and guidelines when extending this codebase.

---

## Code Quality Standards

Before committing, run code formatting and style checks:
1. **Linting and Formatting**:
   We use `ruff` to enforce PEP 8 style standards and code cleanliness.
   ```bash
   # Run ruff checks
   ruff check .
   
   # Automatically fix issues
   ruff check . --fix
   
   # Format code
   ruff format .
   ```

2. **File Structure Guidelines**:
   - Create new Page Objects under `pages/`. All pages should inherit from `BasePage` and declare selectors as class constants at the top of the file.
   - Place all tests in `tests/`. Prefix test files with `test_` and prefix test functions with `test_`.
   - Register any new markers inside `pytest.ini` first to avoid strict-marker warnings.

---

## Adding a New Page Object

Ensure that:
1. The new page inherits from `BasePage`.
2. Locators are defined as constants.
3. Logical browser actions are encapsulated into methods (e.g. `perform_checkout`). Assertions should **never** exist inside Page classes; only in the test files.

Example:
```python
from python_framework.pages.base_page import BasePage

class CheckoutPage(BasePage):
    PAYMENT_BUTTON = "#pay-btn"

    def click_payment(self):
        self.click(self.PAYMENT_BUTTON)
```

---

## Logging Guidelines

Use the framework logger to trace steps clearly:
```python
from python_framework.helpers.logger import logger

logger.info("Clicking the login button")
logger.debug("Debug logging variable contents")
```
All UI interaction wrappers inside `BasePage` already incorporate automated logging, but adding context-specific logs inside your Page classes or tests is highly encouraged.
