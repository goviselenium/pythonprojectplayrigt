using Microsoft.Playwright;
using System.Threading.Tasks;

namespace Framework.Pages
{
    public abstract class BasePage
    {
        protected readonly IPage Page;

        protected BasePage(IPage page)
        {
            Page = page;
        }

        public async Task NavigateToAsync(string url)
        {
            await Page.GotoAsync(url);
        }

        public async Task ClickAsync(string selector)
        {
            await Page.ClickAsync(selector);
        }

        public async Task TypeAsync(string selector, string text)
        {
            await Page.FillAsync(selector, text);
        }

        public async Task<string> GetTextAsync(string selector)
        {
            return await Page.TextContentAsync(selector) ?? string.Empty;
        }

        public async Task<bool> IsVisibleAsync(string selector)
        {
            return await Page.IsVisibleAsync(selector);
        }
    }
}
