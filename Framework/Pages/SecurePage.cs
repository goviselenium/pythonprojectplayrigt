using Microsoft.Playwright;
using System.Threading.Tasks;

namespace Framework.Pages
{
    public class SecurePage : BasePage
    {
        private const string LogoutButtonSelector = "a[href*='logout']";
        private const string SuccessHeaderSelector = "h1";
        private const string FlashMessageSelector = "#flash";

        public SecurePage(IPage page) : base(page)
        {
        }

        public async Task<bool> IsLogoutButtonVisibleAsync()
        {
            try
            {
                await Page.WaitForSelectorAsync(LogoutButtonSelector, new PageWaitForSelectorOptions { State = WaitForSelectorState.Visible, Timeout = 5000 });
                return true;
            }
            catch
            {
                return false;
            }
        }

        public async Task LogoutAsync()
        {
            await ClickAsync(LogoutButtonSelector);
        }

        public async Task<string> GetSuccessHeaderAsync()
        {
            try
            {
                await Page.WaitForSelectorAsync(SuccessHeaderSelector, new PageWaitForSelectorOptions { State = WaitForSelectorState.Visible, Timeout = 5000 });
                return await GetTextAsync(SuccessHeaderSelector);
            }
            catch
            {
                return string.Empty;
            }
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
