using Framework.Pages;
using NUnit.Framework;
using System.Threading.Tasks;

namespace Framework.Tests
{
    [TestFixture]
    public class LoginTests : BaseTest
    {
        [Test]
        [Description("Verify that login succeeds with valid credentials and logout works")]
        public async Task TestLoginSuccess()
        {
            var loginPage = new LoginPage(Page);
            var securePage = new SecurePage(Page);

            // Step 1: Navigate to the Login Page
            await loginPage.NavigateToAsync("/login");

            // Step 2: Login with valid credentials
            await loginPage.LoginAsync("practice", "SuperSecretPassword!");

            // Step 3: Verify user is redirected and logout button is visible
            var header = await securePage.GetSuccessHeaderAsync();
            Assert.That(header, Does.Contain("Secure Area"), "Header text should indicate Secure Area.");

            var isLogoutVisible = await securePage.IsLogoutButtonVisibleAsync();
            Assert.That(isLogoutVisible, Is.True, "Logout button should be visible.");

            var flashMsg = await securePage.GetFlashMessageAsync();
            Assert.That(flashMsg, Does.Contain("You logged into a secure area!"), "Flash message should match success message.");

            // Step 4: Perform Logout
            await securePage.LogoutAsync();

            // Step 5: Verify user logged out successfully
            var logoutFlashMsg = await loginPage.GetFlashMessageAsync();
            Assert.That(logoutFlashMsg, Does.Contain("You logged out of the secure area!"), "Flash message should confirm logout.");
        }

        [Test]
        [Description("Verify that login fails with invalid credentials and shows appropriate error")]
        public async Task TestLoginFailure()
        {
            var loginPage = new LoginPage(Page);

            // Step 1: Navigate to the Login Page
            await loginPage.NavigateToAsync("/login");

            // Step 2: Login with invalid credentials
            await loginPage.LoginAsync("invalid_username", "invalid_password");

            // Step 3: Verify error message is shown
            var flashMsg = await loginPage.GetFlashMessageAsync();
            Assert.That(flashMsg, Does.Contain("Your username is invalid!"), "Error flash message should match expectation.");
        }
    }
}
