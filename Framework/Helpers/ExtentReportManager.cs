using AventStack.ExtentReports;
using AventStack.ExtentReports.Reporter;
using AventStack.ExtentReports.Reporter.Config;
using System;
using System.Collections.Concurrent;
using System.IO;

namespace Framework.Helpers
{
    public static class ExtentReportManager
    {
        private static readonly Lazy<ExtentReports> _extent = new Lazy<ExtentReports>(InitializeReport);
        private static readonly ConcurrentDictionary<string, ExtentTest> _tests = new ConcurrentDictionary<string, ExtentTest>();

        public static ExtentReports Instance => _extent.Value;

        public static ExtentTest GetTest(string testId)
        {
            if (_tests.TryGetValue(testId, out var test))
            {
                return test;
            }
            throw new InvalidOperationException($"Test with ID '{testId}' has not been started in Extent Reports.");
        }

        private static ExtentReports InitializeReport()
        {
            var reportDir = Path.Combine(AppContext.BaseDirectory, "TestResults", "Reports");
            if (!Directory.Exists(reportDir))
            {
                Directory.CreateDirectory(reportDir);
            }

            var reportPath = Path.Combine(reportDir, "index.html");
            var sparkReporter = new ExtentSparkReporter(reportPath);

            sparkReporter.Config.Theme = Theme.Dark;
            sparkReporter.Config.DocumentTitle = "Test Automation Report";
            sparkReporter.Config.ReportName = "Playwright NUnit Regression Suite";

            var extent = new ExtentReports();
            extent.AttachReporter(sparkReporter);

            extent.AddSystemInfo("OS", Environment.OSVersion.ToString());
            extent.AddSystemInfo("Machine Name", Environment.MachineName);
            extent.AddSystemInfo(".NET Version", Environment.Version.ToString());
            extent.AddSystemInfo("Environment", Environment.GetEnvironmentVariable("TEST_ENVIRONMENT") ?? "dev");

            return extent;
        }

        public static void CreateTest(string testId, string testName, string? description = null)
        {
            var test = Instance.CreateTest(testName, description);
            _tests.TryAdd(testId, test);
        }

        public static void Flush()
        {
            Instance.Flush();
        }
    }
}
