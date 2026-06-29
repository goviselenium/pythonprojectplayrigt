import pytest
from python_framework.helpers.logger import logger

@pytest.mark.regression
@pytest.mark.smoke
def test_api_get_status(api_client):
    """Verify that Playwright API client context can make network requests directly."""
    logger.info("Executing test_api_get_status")
    
    # Send a GET request to the home page or a mock service
    response = api_client.get("/")
    
    # Assert standard success status code
    assert response.status == 200, f"API Request failed with status code {response.status}"
    
    # Validate HTML header response
    headers = response.headers
    content_type = headers.get("content-type", "")
    assert "text/html" in content_type, f"Expected HTML content, but got '{content_type}'"
    
    # Validate response body is not empty
    body = response.text()
    assert len(body) > 0, "Response body should not be empty"
    logger.info("API request completed and validated successfully")
