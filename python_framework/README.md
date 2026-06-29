# Python Playwright Pytest Automation Framework

An enterprise-grade, highly optimized UI and API automation testing framework built using Python, `pytest`, and Playwright.

---

## Key Features Implemented

1. **Python Virtual Environment**: Structured `.venv` encapsulation.
2. **Pytest + Playwright**: Native python bindings for high-performance automation.
3. **Folder Structure**: Clean Separation of Concerns (`config`, `helpers`, `pages`, `tests`, `data`).
4. **Page Object Model (POM)**: Decoupled UI logic and assertions.
5. **Base Page Reusable Actions**: High-level wrappers for clicking, typing, waiting, dragging, and hovering.
6. **Multi-Environment JSON Configurations**: Support for `dev`, `uat`, `staging`, and `prod` files.
7. **Custom CLI Args**: Support for overrides like `--env`, `--device`, and `--screenshot-always`.
8. **Multi-Browser Testing**: Chromium, Firefox, WebKit execution.
9. **Headed/Headless toggle**: Toggleable via config JSON or `--headed` parameter.
10. **Screenshot & Tracing**: Automatic on-failure or always capturing.
11. **Video Recording**: High-fidelity video captures managed dynamically per test outcome.
12. **Session Storage Reuse**: Storage state caching (`auth_state.json`) bypassing repetitive logins.
13. **Console, Network, JS Error Listeners**: Listeners recording browser output directly to test logs.
14. **HTML & JUnit XML Reporting**: Customized `pytest-html` reporting attaching media, and JUnit output.
15. **API Verification**: Integrated `api_client` context executing high-speed API tests.
16. **Parallel Execution**: Thread-safe parallel execution supported via `pytest-xdist`.
17. **Code Quality Linting**: Extremely fast code checking using `ruff`.

---

## Getting Started

### 1. Prerequisites
- Python 3.10 or higher installed.

### 2. Local Setup
Clone the repository, navigate to the `python_framework` folder, and execute:

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
# On macOS / Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browser binaries
playwright install
```

---

## Executing Tests

To execute tests, make sure your virtual environment is active.

### 1. Run all tests (headless, default env)
```bash
pytest
```

### 2. Run with HTML Report & JUnit XML output
```bash
pytest --html=TestResults/Reports/index.html --self-contained-html --junitxml=TestResults/junit.xml
```

### 3. Run on a specific environment (e.g. UAT)
```bash
pytest --env uat
```

### 4. Run on a specific browser (e.g. Firefox)
```bash
pytest --browser firefox
```

### 5. Run in headed mode with slow-mo delays
```bash
pytest --headed
```

### 6. Run tests in parallel (e.g. 4 workers)
```bash
pytest -n 4
```

### 7. Run with device emulation (e.g. iPhone 13)
```bash
pytest --device "iPhone 13"
```

### 8. Run specific test markers (e.g. Smoke)
```bash
pytest -m smoke
```

---

## Framework Architecture

- **`config/settings.py`**: Resolves execution settings by combining environment variables and JSON config files.
- **`helpers/logger.py`**: Manages logging to both stdout and `TestResults/Logs/execution.log`.
- **`helpers/data_reader.py`**: Parsers for JSON and CSV file inputs.
- **`pages/base_page.py`**: Reusable low-level wrappers that extend browser capabilities safely.
- **`tests/conftest.py`**: Sets up custom command-line options, hooks, listener attachments, and HTML reporting logic.
