"""pytest plugin — push results to TestRail.

Enable per run:
    .\\venv\\Scripts\\python -m pytest --testrail-run-name "Sprint 12 - smoke"

Mark tests with their TestRail case id:
    @pytest.mark.testrail(case_id=1234)
    def test_login(...): ...

Without --testrail-run-name the plugin stays inert, so ordinary local runs are
untouched. Register it from the repo-root conftest.py (the folder name has a
hyphen, so it is not importable as a package — put it on sys.path first):

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent / "cs-testcase"))
    pytest_plugins = ["report_results"]
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from testrail_client import TestRailClient, TestRailError  # noqa: E402


def pytest_addoption(parser):
    group = parser.getgroup("testrail")
    group.addoption(
        "--testrail-run-name",
        default=None,
        help="Create a TestRail run with this name and post results to it.",
    )
    group.addoption(
        "--testrail-suite-id",
        type=int,
        default=None,
        help="Override TESTRAIL_SUITE_ID for this run.",
    )
    group.addoption(
        "--testrail-keep-open",
        action="store_true",
        help="Leave the TestRail run open instead of closing it at the end.",
    )


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "testrail(case_id): TestRail case this test covers"
    )
    if config.getoption("--testrail-run-name"):
        config.pluginmanager.register(TestRailReporter(config), "testrail-reporter")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Copy the test's TestRail case id onto the report object."""
    outcome = yield
    report = outcome.get_result()
    marker = item.get_closest_marker("testrail")
    if marker is None:
        return
    case_id = marker.kwargs.get("case_id") or (marker.args[0] if marker.args else None)
    if case_id is not None:
        report.testrail_case_id = int(case_id)


class TestRailReporter:
    def __init__(self, config):
        self.config = config
        self.results = {}   # case_id -> result payload
        self.unmapped = []

    # ── collect ──────────────────────────────────────────────────────────────

    def pytest_runtest_logreport(self, report):
        # One result per test: the call phase, or setup when it skips/errors out.
        if report.when == "call":
            pass
        elif report.when == "setup" and not report.passed:
            pass
        else:
            return

        case_id = getattr(report, "testrail_case_id", None)
        if case_id is None:
            if report.when == "call":
                self.unmapped.append(report.nodeid)
            return

        if report.passed:
            status, comment = "passed", f"Passed — {report.nodeid}"
        elif report.skipped:
            status, comment = "blocked", f"Skipped — {report.nodeid}"
        else:
            status = "failed"
            comment = f"Failed — {report.nodeid}\n\n{_trim(report.longreprtext)}"

        # A case covered by several tests counts as failed if any of them fails.
        previous = self.results.get(case_id)
        if previous and previous["status"] == "failed":
            return

        elapsed = int(round(report.duration))
        self.results[case_id] = {
            "case_id": case_id,
            "status": status,
            "comment": comment,
            "elapsed": f"{elapsed}s" if elapsed > 0 else None,
        }

    # ── publish ──────────────────────────────────────────────────────────────

    def pytest_sessionfinish(self, session, exitstatus):
        if self.unmapped:
            print(f"\n[testrail] {len(self.unmapped)} test(s) had no case id marker:")
            for nodeid in self.unmapped:
                print(f"  - {nodeid}")

        if not self.results:
            print("[testrail] No testrail(case_id=...) markers found — nothing posted.")
            return

        run_name = self.config.getoption("--testrail-run-name")
        suite_id = self.config.getoption("--testrail-suite-id")
        try:
            client = TestRailClient()
            run = client.create_run(
                run_name, case_ids=sorted(self.results), suite_id=suite_id
            )
            client.add_results(run["id"], list(self.results.values()))
            if not self.config.getoption("--testrail-keep-open"):
                client.close_run(run["id"])
            print(
                f"[testrail] Posted {len(self.results)} result(s) to "
                f"{client.config.url}/index.php?/runs/view/{run['id']}"
            )
        except (TestRailError, RuntimeError) as exc:
            # Reporting problems must never change the suite's exit status.
            print(f"[testrail] Upload failed: {exc}")


def _trim(text, limit=4000):
    text = text or ""
    return text if len(text) <= limit else text[:limit] + "\n...(truncated)"
