"""TestRail configuration loaded from cs-testcase/.env."""

import os
from pathlib import Path

from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)


def _required(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(
            f"{name} is not set. Fill it in at {ENV_PATH} "
            "(see .env.example for where each value comes from)."
        )
    return value


def _optional_int(name):
    value = os.getenv(name, "").strip()
    return int(value) if value else None


class TestRailConfig:
    """Resolved TestRail settings; raises early if a required value is missing."""

    def __init__(self):
        self.url = _required("TESTRAIL_URL").rstrip("/")
        self.user = _required("TESTRAIL_USER")
        self.api_key = _required("TESTRAIL_API_KEY")
        self.project_id = _optional_int("TESTRAIL_PROJECT_ID")
        self.suite_id = _optional_int("TESTRAIL_SUITE_ID")

    @property
    def api_base(self):
        return f"{self.url}/index.php?/api/v2"
