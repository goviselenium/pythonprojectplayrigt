import os
import time
import urllib.request
from pathlib import Path
import pytest
from python_framework.config import settings
from python_framework.helpers.logger import logger

def pytest_addoption(parser):
    """Register custom CLI options."""
    parser.addoption("--env", action="store", default=None, help="Target execution environment (dev, uat, staging, prod)")
    parser.addoption("--screenshot-always", action="store_true", default=False, help="Capture screenshot on test success too")
    parser.addoption("--capture-full-page", action="store_true", default=False, help="Capture full page height screenshots")

def pytest_sessionstart(session):
    """Runs before any tests are executed. Performs environment validation."""
    cli_env = session.config.getoption("--env")
    if cli_env:
        # Override target environment variable
        os.environ["TEST_ENVIRONMENT"] = cli_env
        logger.info(f"Overriding TEST_ENVIRONMENT environment variable with: '{cli_env}'")

    # Access base URL to validate connectivity
    base_url = settings.base_url
    if base_url:
        logger.info(f"Validating environment connectivity for base URL: {base_url}")
        try:
            req = urllib.request.Request(base_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as response:
                logger.info(f"Connectivity check succeeded. HTTP status: {response.status}")
        except Exception as e:
            logger.warning(f"Connectivity check to {base_url} failed: {e}. Proceeding with test execution anyway.")

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Customize browser context options (URL, recording, permissions, device emulation)."""
    args = {**browser_context_args}

    # 6. Base URL
    if settings.base_url:
        args["base_url"] = settings.base_url

    # 33. Browser permissions handling
    args["permissions"] = ["geolocation", "notifications"]

    # 13. Video recording settings
    if settings.video_mode in ["Always", "OnFailure"]:
        base_dir = Path(__file__).parent.parent
        video_dir = base_dir / "TestResults" / "Videos"
        video_dir.mkdir(parents=True, exist_ok=True)
        args["record_video_dir"] = str(video_dir)
        args["record_video_size"] = {"width": 1280, "height": 720}

    return args

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Customize browser launch options (headed/headless, slow-mo)."""
    args = {**browser_type_launch_args}
    # 8. & 9. Multi-browser & Headless/Headed support
    args["headless"] = settings.headless
    args["slow_mo"] = settings.slow_mo
    return args

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Intercept test execution reports to capture failure/success status."""
    outcome = yield
    report = outcome.get_result()
    # Store the report on the item so it is accessible inside the test teardown fixture
    setattr(item, f"rep_{report.when}", report)

    # 15. HTML Report updates (attach screenshots, videos, traces)
    extra = getattr(report, "extra", [])
    if report.when == "call":
        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html:
            # Check for screenshot attachment
            ss_path = getattr(item, "screenshot_saved_path", None)
            if ss_path and os.path.exists(ss_path):
                # Relative path from Reports directory (TestResults/Reports/)
                rel_ss = f"../Screenshots/{os.path.basename(ss_path)}"
                extra.append(pytest_html.extras.image(rel_ss, name="Screenshot"))

            # Check for video attachment
            video_path = getattr(item, "video_saved_path", None)
            if video_path and os.path.exists(video_path):
                rel_vid = f"../Videos/{os.path.basename(video_path)}"
                extra.append(pytest_html.extras.html(f'<video src="{rel_vid}" controls width="320" height="240"></video>'))

            # Check for trace attachment
            trace_path = getattr(item, "trace_saved_path", None)
            if trace_path and os.path.exists(trace_path):
                rel_trace = f"../Traces/{os.path.basename(trace_path)}"
                extra.append(pytest_html.extras.html(f'<a href="{rel_trace}" download>Download Trace File</a>'))

        report.extra = extra

@pytest.fixture
def page(context, pytestconfig, request):
    """Custom page fixture that manages listeners, screenshots, videos, and traces."""
    # 12. Trace Capture
    if settings.trace_mode in ["Always", "OnFailure"]:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    page = context.new_page()

    # 27. Browser Console Log Capture
    page.on("console", lambda msg: logger.info(f"Browser Console [{msg.type}]: {msg.text}"))
def _finalize_page_context(page, context, request, pytestconfig, js_errors=None):
    """Helper to finalize page/context (logs, screenshots, traces, videos, cleaning unneeded files)."""
    # Setup teardown properties
    report_call = getattr(request.node, "rep_call", None)
    failed = report_call is not None and report_call.failed

    # Report JavaScript exceptions caught
    if js_errors:
        for err in js_errors:
            logger.error(f"Page uncaught JavaScript error: {err}")

    base_dir = Path(__file__).parent.parent
    test_name = request.node.name
    screenshot_always = pytestconfig.getoption("--screenshot-always")
    full_page = pytestconfig.getoption("--capture-full-page")

    # 10. & 11. Screenshot on Failure / Full-page screenshot support
    screenshot_path = None
    if settings.screenshot_mode == "Always" or screenshot_always or (settings.screenshot_mode == "OnFailure" and failed):
        ss_dir = base_dir / "TestResults" / "Screenshots"
        ss_dir.mkdir(parents=True, exist_ok=True)
        screenshot_path = ss_dir / f"{test_name}_{int(time.time())}.png"
        try:
            page.screenshot(path=str(screenshot_path), full_page=full_page)
            logger.info(f"Screenshot captured: {screenshot_path}")
            setattr(request.node, "screenshot_saved_path", str(screenshot_path))
        except Exception as e:
            logger.warning(f"Failed to capture page screenshot: {e}")

    # 12. Trace Capture
    if settings.trace_mode == "Always" or (settings.trace_mode == "OnFailure" and failed):
        trace_dir = base_dir / "TestResults" / "Traces"
        trace_dir.mkdir(parents=True, exist_ok=True)
        trace_path = trace_dir / f"{test_name}_trace.zip"
        try:
            context.tracing.stop(path=str(trace_path))
            logger.info(f"Trace zip captured: {trace_path}")
            setattr(request.node, "trace_saved_path", str(trace_path))
        except Exception as e:
            logger.warning(f"Failed to save trace zip: {e}")
    else:
        try:
            context.tracing.stop()
        except Exception:
            pass

    # 13. Video Recording Teardown
    video = page.video
    video_path = video.path() if video else None

    # Close page and context first to flush media files to disk
    page.close()
    context.close()

    if video_path and os.path.exists(video_path):
        if settings.video_mode == "Always" or (settings.video_mode == "OnFailure" and failed):
            video_dir = base_dir / "TestResults" / "Videos"
            video_dir.mkdir(parents=True, exist_ok=True)
            custom_video_path = video_dir / f"{test_name}_video.webm"
            try:
                os.rename(video_path, str(custom_video_path))
                logger.info(f"Video captured: {custom_video_path}")
                setattr(request.node, "video_saved_path", str(custom_video_path))
            except Exception as e:
                logger.warning(f"Failed to rename video file: {e}")
        else:
            # Delete video if not requested
            try:
                os.remove(video_path)
            except Exception:
                pass

@pytest.fixture
def page(context, pytestconfig, request):
    """Custom page fixture that manages listeners, screenshots, videos, and traces."""
    if settings.trace_mode in ["Always", "OnFailure"]:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    page = context.new_page()

    # 27. Browser Console Log Capture
    page.on("console", lambda msg: logger.info(f"Browser Console [{msg.type}]: {msg.text}"))

    # 28. JavaScript Error Capture
    js_errors = []
    page.on("pageerror", lambda exc: js_errors.append(exc))

    # 29. Network Response Capture
    page.on("response", lambda resp: logger.debug(f"Network: {resp.status} {resp.url}"))

    yield page

    _finalize_page_context(page, context, request, pytestconfig, js_errors)

# 30. API Testing Support Context Fixture
@pytest.fixture(scope="session")
def api_client(playwright):
    """Provides a custom, high-speed APIRequestContext mapping to target configurations."""
    request_context = playwright.request.new_context(
        base_url=settings.base_url or "https://practice.expandtesting.com"
    )
    yield request_context
    request_context.dispose()

# 31. Login Session Reuse / Storage State support
@pytest.fixture(scope="session")
def auth_state(browser):
    """Performs global authentication once, caching session to auth_state.json for reuse."""
    base_dir = Path(__file__).parent.parent
    state_path = base_dir / "TestResults" / "auth_state.json"
    
    if not state_path.exists():
        logger.info("Global auth state not found. Initiating setup login session...")
        context = browser.new_context(base_url=settings.base_url)
        page = context.new_page()
        
        # Execute login sequence using practice site
        page.goto("/login")
        page.fill("#username", "practice")
        page.fill("#password", "SuperSecretPassword!")
        page.click("button[type='submit']")
        
        # Verify success header
        page.wait_for_selector("h1", state="visible")
        
        # Save storage state
        state_path.parent.mkdir(parents=True, exist_ok=True)
        context.storage_state(path=str(state_path))
        logger.info(f"Successfully cached storage state to: {state_path}")
        
        page.close()
        context.close()
        
    return str(state_path)

@pytest.fixture
def authed_page(browser, auth_state, browser_context_args, pytestconfig, request):
    """Provides a pre-authenticated Page using storage state session reuse with full teardown reporting."""
    args = {**browser_context_args, "storage_state": auth_state}
    context = browser.new_context(**args)
    
    if settings.trace_mode in ["Always", "OnFailure"]:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    page = context.new_page()

    # Capture logs
    page.on("console", lambda msg: logger.info(f"Browser Console [{msg.type}]: {msg.text}"))
    
    js_errors = []
    page.on("pageerror", lambda exc: js_errors.append(exc))

    yield page

    _finalize_page_context(page, context, request, pytestconfig, js_errors)
