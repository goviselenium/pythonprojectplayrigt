import os
import json
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict

class TestSettings(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    base_url: str = Field("", alias="BaseUrl")
    browser_type: str = Field("Chromium", alias="BrowserType")
    headless: bool = Field(True, alias="Headless")
    timeout_milliseconds: int = Field(30000, alias="TimeoutMilliseconds")
    slow_mo: int = Field(0, alias="SlowMo")
    screenshot_mode: str = Field("OnFailure", alias="ScreenshotMode")
    video_mode: str = Field("OnFailure", alias="VideoMode")
    trace_mode: str = Field("OnFailure", alias="TraceMode")

def load_settings() -> TestSettings:
    env = os.getenv("TEST_ENVIRONMENT", "dev").strip().lower()
    
    # Locate configuration path
    base_path = Path(__file__).parent.parent
    base_config_path = base_path / "appsettings.json"
    env_config_path = base_path / f"appsettings.{env}.json"
    
    config_data = {}
    
    # Load base config
    if base_config_path.exists():
        try:
            with open(base_config_path, "r", encoding="utf-8") as f:
                config_data.update(json.load(f))
        except Exception as e:
            print(f"Error reading base config: {e}")
            
    # Load environment override config
    if env_config_path.exists():
        try:
            with open(env_config_path, "r", encoding="utf-8") as f:
                config_data.update(json.load(f))
        except Exception as e:
            print(f"Error reading env-specific config: {e}")
            
    # Override settings using environment variables (secure secret handling & pipeline overrides)
    # Check both exact uppercase keys and standard names
    for key, env_var in [
        ("BaseUrl", "BASE_URL"),
        ("BrowserType", "BROWSER"),
        ("ScreenshotMode", "SCREENSHOT_MODE"),
        ("VideoMode", "VIDEO_MODE"),
        ("TraceMode", "TRACE_MODE")
    ]:
        val = os.getenv(env_var)
        if val:
            config_data[key] = val

    headless_env = os.getenv("HEADLESS")
    if headless_env is not None:
        config_data["Headless"] = headless_env.lower() in ("1", "true", "yes")

    timeout_env = os.getenv("TIMEOUT_MILLISECONDS")
    if timeout_env:
        try:
            config_data["TimeoutMilliseconds"] = int(timeout_env)
        except ValueError:
            pass

    slow_mo_env = os.getenv("SLOW_MO")
    if slow_mo_env:
        try:
            config_data["SlowMo"] = int(slow_mo_env)
        except ValueError:
            pass

    return TestSettings(**config_data)

settings = load_settings()
