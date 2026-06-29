using AventStack.ExtentReports;
using Framework.Config;
using Framework.Helpers;
using Microsoft.Playwright;
using Microsoft.Playwright.NUnit;
using NUnit.Framework;
using NUnit.Framework.Interfaces;
using System;
using System.IO;
using System.Threading.Tasks;

namespace Framework.Tests
{
    [Parallelizable(ParallelScope.Self)]
    public class BaseTest : PageTest
    {
        static BaseTest()
        {
            try
            {
                var settings = ConfigReader.Settings;
                Environment.SetEnvironmentVariable("BROWSER", settings.BrowserType.ToLowerInvariant());
                if (!settings.Headless)
                {
                    Environment.SetEnvironmentVariable("HEADED", "1");
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error during static initialization of BaseTest: {ex.Message}");
            }
        }

        [OneTimeSetUp]
        public void OneTimeSetUp()
        {
            // Initialize ExtentReports
            _ = ExtentReportManager.Instance;
        }

        public override BrowserNewContextOptions ContextOptions()
        {
            var options = new BrowserNewContextOptions();
            var settings = ConfigReader.Settings;

            if (!string.IsNullOrEmpty(settings.BaseUrl))
            {
                options.BaseURL = settings.BaseUrl;
            }

            // Set video record settings
            if (settings.VideoMode == "Always" || settings.VideoMode == "OnFailure")
            {
                options.RecordVideoDir = Path.Combine(AppContext.BaseDirectory, "TestResults", "Videos");
                options.RecordVideoSize = new RecordVideoSize { Width = 1280, Height = 720 };
            }

            return options;
        }

        [SetUp]
        public async Task SetUp()
        {
            var testId = TestContext.CurrentContext.Test.ID;
            var testName = TestContext.CurrentContext.Test.Name;
            var description = TestContext.CurrentContext.Test.Properties.Get("Description")?.ToString();
            
            // Register test in Extent Report
            ExtentReportManager.CreateTest(testId, testName, description);
            var extentTest = ExtentReportManager.GetTest(testId);
            extentTest.Log(Status.Info, $"Test started: {testName}");

            // Start Tracing
            var settings = ConfigReader.Settings;
            if (settings.TraceMode == "Always" || settings.TraceMode == "OnFailure")
            {
                await Context.Tracing.StartAsync(new TracingStartOptions
                {
                    Screenshots = true,
                    Snapshots = true,
                    Sources = true
                });
            }
        }

        [TearDown]
        public async Task TearDown()
        {
            var testId = TestContext.CurrentContext.Test.ID;
            var testName = TestContext.CurrentContext.Test.Name;
            var outcome = TestContext.CurrentContext.Result.Outcome;
            var settings = ConfigReader.Settings;
            var isFailed = outcome.Status == TestStatus.Failed;
            var extentTest = ExtentReportManager.GetTest(testId);

            // Handle Extent Test Result
            if (isFailed)
            {
                extentTest.Log(Status.Fail, $"Test Failed: {TestContext.CurrentContext.Result.Message}");
                if (!string.IsNullOrEmpty(TestContext.CurrentContext.Result.StackTrace))
                {
                    extentTest.Log(Status.Fail, $"Stack Trace:<br/><pre>{TestContext.CurrentContext.Result.StackTrace}</pre>");
                }
            }
            else if (outcome.Status == TestStatus.Skipped)
            {
                extentTest.Log(Status.Skip, "Test Skipped");
            }
            else
            {
                extentTest.Log(Status.Pass, "Test Passed");
            }

            // Capture screenshot
            if (settings.ScreenshotMode == "Always" || (settings.ScreenshotMode == "OnFailure" && isFailed))
            {
                try
                {
                    var screenshotDir = Path.Combine(AppContext.BaseDirectory, "TestResults", "Screenshots");
                    if (!Directory.Exists(screenshotDir))
                    {
                        Directory.CreateDirectory(screenshotDir);
                    }
                    var screenshotPath = Path.Combine(screenshotDir, $"{testName}_{DateTime.Now:yyyyMMdd_HHmmss}.png");
                    await Page.ScreenshotAsync(new PageScreenshotOptions { Path = screenshotPath });
                    
                    var relativeScreenshotPath = $"../Screenshots/{Path.GetFileName(screenshotPath)}";
                    extentTest.Log(Status.Info, "Screenshot on completion:",
                        MediaEntityBuilder.CreateScreenCaptureFromPath(relativeScreenshotPath).Build());
                }
                catch (Exception ex)
                {
                    extentTest.Log(Status.Warning, $"Failed to capture screenshot: {ex.Message}");
                }
            }

            // Capture Trace
            if (settings.TraceMode == "Always" || (settings.TraceMode == "OnFailure" && isFailed))
            {
                try
                {
                    var traceDir = Path.Combine(AppContext.BaseDirectory, "TestResults", "Traces");
                    if (!Directory.Exists(traceDir))
                    {
                        Directory.CreateDirectory(traceDir);
                    }
                    var tracePath = Path.Combine(traceDir, $"{testName}_trace.zip");
                    await Context.Tracing.StopAsync(new TracingStopOptions { Path = tracePath });
                    
                    var relativeTracePath = $"../Traces/{Path.GetFileName(tracePath)}";
                    extentTest.Log(Status.Info, $"Trace saved. <a href='{relativeTracePath}' target='_blank'>Download Trace File</a>");
                }
                catch (Exception ex)
                {
                    extentTest.Log(Status.Warning, $"Failed to save trace: {ex.Message}");
                }
            }
            else
            {
                try
                {
                    await Context.Tracing.StopAsync();
                }
                catch
                {
                    // Ignore
                }
            }

            // Capture Video
            IVideo? video = null;
            try
            {
                video = Page.Video;
            }
            catch
            {
                // Ignore
            }

            try
            {
                await Page.CloseAsync();
                await Context.CloseAsync();
            }
            catch
            {
                // Ignore
            }

            if (video != null)
            {
                var videoDir = Path.Combine(AppContext.BaseDirectory, "TestResults", "Videos");
                if (!Directory.Exists(videoDir))
                {
                    Directory.CreateDirectory(videoDir);
                }
                var customVideoPath = Path.Combine(videoDir, $"{testName}_video.webm");

                if (settings.VideoMode == "Always" || (settings.VideoMode == "OnFailure" && isFailed))
                {
                    try
                    {
                        await video.SaveAsAsync(customVideoPath);
                        var relativeVideoPath = $"../Videos/{Path.GetFileName(customVideoPath)}";
                        extentTest.Log(Status.Info, $"Video saved. <a href='{relativeVideoPath}' target='_blank'>Play Video</a>");
                    }
                    catch (Exception ex)
                    {
                        extentTest.Log(Status.Warning, $"Failed to save video: {ex.Message}");
                    }
                }
                else
                {
                    try
                    {
                        await video.DeleteAsync();
                    }
                    catch
                    {
                        // Ignore
                    }
                }
            }
        }

        [OneTimeTearDown]
        public void OneTimeTearDown()
        {
            ExtentReportManager.Flush();
        }
    }
}
