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
