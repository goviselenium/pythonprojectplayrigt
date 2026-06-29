namespace Framework.Config
{
    public class TestSettings
    {
        public string BaseUrl { get; set; } = string.Empty;
        public string BrowserType { get; set; } = "Chromium";
        public bool Headless { get; set; } = true;
        public int TimeoutMilliseconds { get; set; } = 30000;
        public int SlowMo { get; set; } = 0;
        public string ScreenshotMode { get; set; } = "OnFailure"; // Always, OnFailure, Never
        public string VideoMode { get; set; } = "OnFailure";      // Always, OnFailure, Never
        public string TraceMode { get; set; } = "OnFailure";      // Always, OnFailure, Never
    }
}
