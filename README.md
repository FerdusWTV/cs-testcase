# cs-testcase — TestRail integration

Connects the ConnectStudio Selenium suite to TestRail
(`https://tuliptech.testrail.io`) over the REST API v2.

## Files

| File | Purpose |
|------|---------|
| `.env` | Your credentials — git-ignored, fill this in |
| `.env.example` | Template showing where each value comes from |
| `config.py` | Loads and validates `.env` |
| `testrail_client.py` | API client: read/create cases, open runs, post results |
| `check_connection.py` | One-shot credential + connectivity check |
| `report_results.py` | Push a pytest run's results into a new TestRail run |

## Setup

1. Fill in `.env`:
   - `TESTRAIL_USER` — your TestRail login email
   - `TESTRAIL_API_KEY` — My Settings → API Keys → Add Key (shown once)
   - `TESTRAIL_PROJECT_ID` — from `/index.php?/admin/projects/overview`
   - `TESTRAIL_SUITE_ID` — optional default suite
2. TestRail admin must have **Administration → Site Settings → API → Enable API** on.
3. Verify:

   ```
   .\venv\Scripts\python cs-testcase\check_connection.py
   ```

   It prints your visible projects and suites, so you can read the ids off it if
   you left them blank.

## Posting a pytest run to TestRail

Map each pytest test to a TestRail case id with a marker:

```python
import pytest

@pytest.mark.testrail(case_id=1234)
def test_login_with_valid_credentials(driver):
    ...
```

Then:

```
.\venv\Scripts\python -m pytest --testrail-run-name "Sprint 12 — smoke"
```

`report_results.py` is a pytest plugin: it collects `testrail` markers, opens a
run, posts one result per case, and closes the run. Without
`--testrail-run-name` it stays inert, so normal local runs are unaffected.

Register it in the repo-root `conftest.py` (the folder name has a hyphen, so it
is not importable as a package — put it on `sys.path` first):

```python
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "cs-testcase"))
pytest_plugins = ["report_results"]
```

## Using the client directly

```python
from testrail_client import TestRailClient

client = TestRailClient()
existing = client.find_case_by_title("Login with valid credentials")
if not existing:
    client.create_case(section_id=5, title="Login with valid credentials",
                       steps="1. Open login\n2. Submit valid creds",
                       expected="Dashboard loads")
```

## Notes

- Only the standard library plus `python-dotenv` is used — no new dependency.
- Result statuses accepted as names: `passed`, `blocked`, `untested`, `retest`,
  `failed`.
- `find_case_by_title` is an exact, case-insensitive title match — run it before
  creating a case to avoid duplicates.
