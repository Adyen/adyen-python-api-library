import json
import os
from pathlib import Path

CONFIG_ENV = "ADYEN_API_LIBRARIES_INTEGRATION_TEST_CONFIG"
CONFIG_FILE = Path(__file__).with_name("test-config.json")
REQUIRED_FIELDS = ("apiKey", "merchantAccount", "pspReference")


def load_config():
    raw = os.getenv(CONFIG_ENV, "")
    if not raw.strip():
        try:
            raw = CONFIG_FILE.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise ValueError(
                f"Set {CONFIG_ENV} or copy integration/test-config.example.json "
                "to integration/test-config.json and fill in the values."
            ) from None
        except (OSError, UnicodeError):
            raise ValueError("Cannot read integration/test-config.json.") from None

    try:
        config = json.loads(raw)
    except ValueError:
        raise ValueError("Invalid integration test configuration JSON.") from None
    if not isinstance(config, dict):
        raise ValueError("Integration test configuration must be a JSON object.")

    invalid = [
        key
        for key in REQUIRED_FIELDS
        if not isinstance(config.get(key), str) or not config[key].strip()
    ]
    if invalid:
        raise ValueError(f"Expected non-blank strings for: {', '.join(invalid)}.")
    return {key: config[key].strip() for key in REQUIRED_FIELDS}
