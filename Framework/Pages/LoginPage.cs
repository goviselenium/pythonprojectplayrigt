using Microsoft.Playwright;
using System.Threading.Tasks;

namespace Framework.Pages
{
    public class LoginPage : BasePage
    {
        private const string UsernameSelector = "#username";
        private const string PasswordSelector = "#password";
        private const string SubmitButtonSelector = "button[type='submit']";
        private const string FlashMessageSelector = "#flash";

        public LoginPage(IPage page) : base(page)
        {
        }

        public async Task LoginAsync(string username, string password)
        {
            // Clear inputs if needed, Playwright FillAsync does this automatically
            await TypeAsync(UsernameSelector, username);
            await TypeAsync(PasswordSelector, password);
            await ClickAsync(SubmitButtonSelector);
        }

        public async Task<string> GetFlashMessageAsync()
        {
            try
            {
                await Page.WaitForSelectorAsync(FlashMessageSelector, new PageWaitForSelectorOptions { State = WaitForSelectorState.Visible, Timeout = 5000 });
                return await GetTextAsync(FlashMessageSelector);
            }
            catch
            {
                return string.Empty;
            }
        }
    }
}
