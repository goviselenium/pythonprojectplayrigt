import pytest
from python_framework.pages.login_page import LoginPage
from python_framework.pages.secure_page import SecurePage
from python_framework.helpers.logger import logger
from python_framework.helpers.data_reader import DataReader
from pathlib import Path

# Resolve data path
DATA_PATH = Path(__file__).parent.parent / "data"

@pytest.mark.regression
@pytest.mark.smoke
def test_login_success(page):
    """Verify that login succeeds with valid credentials and logout works."""
    logger.info("Executing test_login_success")
    login_page = LoginPage(page)
    secure_page = SecurePage(page)

    # Step 1: Navigate to the Login Page
    login_page.navigate_to("/login")

    # Step 2: Login with valid credentials
    login_page.login("practice", "SuperSecretPassword!")

    # Step 3: Verify user is redirected and logout button is visible
    header = secure_page.get_success_header()
    assert "Secure Area" in header, f"Header '{header}' should contain 'Secure Area'"

    is_logout_visible = secure_page.is_logout_button_visible()
    assert is_logout_visible is True, "Logout button should be visible"

    flash_msg = secure_page.get_flash_message()
    assert "You logged into a secure area!" in flash_msg, f"Unexpected flash message: {flash_msg}"

    # Step 4: Perform Logout
    secure_page.logout()

    # Step 5: Verify user logged out successfully
    logout_flash_msg = login_page.get_flash_message()
    assert "You logged out of the secure area!" in logout_flash_msg, f"Unexpected logout flash message: {logout_flash_msg}"

@pytest.mark.regression
@pytest.mark.sanity
def test_login_failure(page):
    """Verify that login fails with invalid credentials and shows appropriate error."""
    logger.info("Executing test_login_failure")
    login_page = LoginPage(page)

    # Step 1: Navigate to the Login Page
    login_page.navigate_to("/login")

    # Step 2: Login with invalid credentials
    login_page.login("invalid_username", "invalid_password")

    # Step 3: Verify error message is shown
    flash_msg = login_page.get_flash_message()
    assert "Your username is invalid!" in flash_msg, f"Unexpected failure message: {flash_msg}"

@pytest.mark.regression
@pytest.mark.sanity
def test_secure_area_with_session_reuse(authed_page):
    """Verify that using a pre-authenticated session (storage state) bypasses login page steps."""
    logger.info("Executing test_secure_area_with_session_reuse")
    secure_page = SecurePage(authed_page)
    
    # Navigate directly to the secure landing zone (bypassing login)
    secure_page.navigate_to("/secure")
    
    # Assert we are already logged in and header is visible
    header = secure_page.get_success_header()
    assert "Secure Area" in header, f"Failed to access secure area via storage state. Header: '{header}'"
    assert secure_page.is_logout_button_visible() is True, "Logout button should be visible on pre-authenticated page"

# 24. JSON/CSV Parameterized Test Data Reader demo
def get_user_credentials():
    json_file = DATA_PATH / "users.json"
    if not json_file.exists():
        # Fallback if file doesn't exist yet in execution path
        return [("practice", "SuperSecretPassword!", True), ("invalid", "invalid", False)]
    data = DataReader.read_json(json_file)
    return [(item["username"], item["password"], item["expected_success"]) for item in data]

@pytest.mark.regression
@pytest.mark.parametrize("username,password,expected_success", get_user_credentials())
def test_login_data_driven(page, username, password, expected_success):
    """Data-driven test verifying multiple login credential scenarios."""
    logger.info(f"Executing test_login_data_driven for user: {username}")
    login_page = LoginPage(page)
    secure_page = SecurePage(page)

    login_page.navigate_to("/login")
    login_page.login(username, password)

    if expected_success:
        assert "Secure Area" in secure_page.get_success_header()
    else:
        assert "Your username is invalid!" in login_page.get_flash_message()
