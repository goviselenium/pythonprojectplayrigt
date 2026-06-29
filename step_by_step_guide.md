# C# Playwright NUnit Automation Framework - Step-by-Step Guide

This guide details the step-by-step implementation, files, and design choices made to build the Playwright NUnit test automation framework.

---

## Step 1: Solution and Project Configurations

We initialized the class library targeting `.NET 8` and referenced standard Playwright, Extent Reports, and Configuration Extensions.

*   **File:** [Framework.csproj](file:///d:/compFrameworkNet/Framework/Framework.csproj)
*   **Key Highlights:** 
    *   Targets `net8.0` with `RollForward` set to `LatestMajor` to run on systems with newer runtimes (e.g. `.NET 10`).
    *   Configures compilation copy rules to output all environment-specific JSON files to the output directory on build.

```xml
<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <LangVersion>latest</LangVersion>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <IsPackable>false</IsPackable>
    <RollForward>LatestMajor</RollForward>
  </PropertyGroup>

  <ItemGroup>
    <None Update="appsettings*.json">
      <CopyToOutputDirectory>PreserveNewest</CopyToOutputDirectory>
    </None>
  </ItemGroup>

  <ItemGroup>
    <PackageReference Include="coverlet.collector" Version="6.0.4" />
    <PackageReference Include="ExtentReports" Version="5.0.4" />
    <PackageReference Include="Microsoft.Extensions.Configuration.Binder" Version="10.0.9" />
    <PackageReference Include="Microsoft.Extensions.Configuration.Json" Version="10.0.9" />
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.13.0" />
    <PackageReference Include="Microsoft.Playwright.NUnit" Version="1.61.0" />
    <PackageReference Include="NUnit" Version="4.3.2" />
    <PackageReference Include="NUnit.Analyzers" Version="4.6.0" />
    <PackageReference Include="NUnit3TestAdapter" Version="5.0.0" />
  </ItemGroup>

  <ItemGroup>
    <Using Include="NUnit.Framework" />
  </ItemGroup>

</Project>
```

---

## Step 2: Multi-Environment Configurations

We established base configurations and overlay settings for `dev`, `uat`, `staging`, and `prod` environments.

*   **Files:**
    *   [appsettings.json](file:///d:/compFrameworkNet/Framework/appsettings.json) (Base configuration)
    *   [appsettings.dev.json](file:///d:/compFrameworkNet/Framework/appsettings.dev.json) (DEV URLs and headed/headless behavior)
    *   [appsettings.uat.json](file:///d:/compFrameworkNet/Framework/appsettings.uat.json) (UAT URLs)
    *   [appsettings.staging.json](file:///d:/compFrameworkNet/Framework/appsettings.staging.json) (Staging URLs)
    *   [appsettings.prod.json](file:///d:/compFrameworkNet/Framework/appsettings.prod.json) (PROD URLs)

---

## Step 3: Strong-Typed Configuration Readers

We implemented a class to represent configuration values and a static manager class that checks the `TEST_ENVIRONMENT` environment variable (defaulting to `dev`) to load and overlay the settings.

*   **Files:**
    *   [Config/TestSettings.cs](file:///d:/compFrameworkNet/Framework/Config/TestSettings.cs) (C# settings class)
    *   [Config/ConfigReader.cs](file:///d:/compFrameworkNet/Framework/Config/ConfigReader.cs) (Loads JSON files using `ConfigurationBuilder`)

```csharp
using Microsoft.Extensions.Configuration;
using System;
using System.IO;

namespace Framework.Config
{
    public static class ConfigReader
    {
        private static readonly Lazy<TestSettings> _settings = new Lazy<TestSettings>(LoadSettings);

        public static TestSettings Settings => _settings.Value;

        private static TestSettings LoadSettings()
        {
            var env = Environment.GetEnvironmentVariable("TEST_ENVIRONMENT");
            if (string.IsNullOrWhiteSpace(env))
            {
                env = "dev";
            }
            env = env.Trim().ToLowerInvariant();

            var basePath = AppContext.BaseDirectory;

            var builder = new ConfigurationBuilder()
                .SetBasePath(basePath)
                .AddJsonFile("appsettings.json", optional: false, reloadOnChange: true)
                .AddJsonFile($"appsettings.{env}.json", optional: true, reloadOnChange: true);

            var configuration = builder.Build();
            var settings = new TestSettings();
            configuration.Bind(settings);

            return settings;
        }
    }
}
```

---

## Step 4: Asynchronous Thread-Safe Extent Report Manager

We constructed a reporting manager using `ConcurrentDictionary` and NUnit's unique Test ID to prevent report logging collisions when tests execute concurrently across asynchronous thread-pool context switches.

*   **File:** [Helpers/ExtentReportManager.cs](file:///d:/compFrameworkNet/Framework/Helpers/ExtentReportManager.cs)
*   **Key Highlights:** Hooks the `ExtentSparkReporter` class, overrides style themes to Dark, and records system metadata.

```csharp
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
```

---

## Step 5: Page Object Model (POM) Structure

We structured the design pattern wrapping browser operations in a base class and exposing page-specific selectors/assertions.

*   **Files:**
    *   [Pages/BasePage.cs](file:///d:/compFrameworkNet/Framework/Pages/BasePage.cs) (Reusable browser interactions)
    *   [Pages/LoginPage.cs](file:///d:/compFrameworkNet/Framework/Pages/LoginPage.cs) (Input fields and flash message check)
    *   [Pages/SecurePage.cs](file:///d:/compFrameworkNet/Framework/Pages/SecurePage.cs) (Redirection headers and logout actions)
*   **Key Highlights:** Implemented `WaitForSelectorAsync` with customized timeouts to guarantee element readiness, avoiding timing issues.

---

## Step 6: Custom NUnit Base Test Class

We created a base class that manages the browser lifecycle, setup configuration, and media file collection.

*   **File:** [Tests/BaseTest.cs](file:///d:/compFrameworkNet/Framework/Tests/BaseTest.cs)
*   **Key Highlights:** 
    *   `[SetUp]`: Launches Extent test logs and begins Playwright context tracing.
    *   `[TearDown]`: Extracts test success status, captures page screenshots on failure, stops and saves ZIP traces, closes pages/contexts, and saves target video recordings before deleting temp files.
    *   `[OneTimeTearDown]`: Flushes all logs to the Extent Spark HTML reporter.

---

## Step 7: Sample Test Suite

We created standard assertions verifying successful redirections, logins, logouts, and invalid login warnings.

*   **File:** [Tests/LoginTests.cs](file:///d:/compFrameworkNet/Framework/Tests/LoginTests.cs)

---

## Step 8: Azure DevOps Pipeline Configurations

We created the YAML deployment instructions for automated executions.

*   **File:** [azure-pipelines.yml](file:///d:/compFrameworkNet/azure-pipelines.yml)
