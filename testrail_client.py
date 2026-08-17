"""Minimal TestRail API v2 client for the ConnectStudio suite.

Covers what the QA workflow actually needs: read projects/suites/sections/cases,
create or update cases, open a run, post results, close the run.

TestRail result status ids:
    1 passed, 2 blocked, 3 untested, 4 retest, 5 failed
"""

import base64
import json
import urllib.error
import urllib.parse
import urllib.request

from config import TestRailConfig

STATUS_IDS = {
    "passed": 1,
    "blocked": 2,
    "untested": 3,
    "retest": 4,
    "failed": 5,
}


class TestRailError(RuntimeError):
    """A non-2xx response from the TestRail API."""


class TestRailClient:
    def __init__(self, config=None):
        self.config = config or TestRailConfig()
        token = f"{self.config.user}:{self.config.api_key}".encode()
        self._auth = base64.b64encode(token).decode()

    # ── transport ────────────────────────────────────────────────────────────

    def _request(self, method, endpoint, payload=None):
        url = f"{self.config.api_base}/{endpoint}"
        body = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(url, data=body, method=method)
        request.add_header("Content-Type", "application/json")
        request.add_header("Authorization", f"Basic {self._auth}")

        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read().decode()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")
            raise TestRailError(
                f"{method} {endpoint} -> HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise TestRailError(
                f"{method} {endpoint} -> could not reach {self.config.url} "
                f"({exc.reason}). VPN connected?"
            ) from exc

        return json.loads(raw) if raw else {}

    def _get(self, endpoint):
        return self._request("GET", endpoint)

    def _post(self, endpoint, payload):
        return self._request("POST", endpoint, payload)

    # TestRail paginates most collection endpoints (250 per page by default).
    def _get_all(self, endpoint, key):
        offset, items = 0, []
        while True:
            # Endpoints already sit behind ?/api/v2/..., so extra params use "&".
            page = self._get(f"{endpoint}&offset={offset}")
            batch = page.get(key, page) if isinstance(page, dict) else page
            items.extend(batch)
            if len(batch) < 250:
                return items
            offset += len(batch)

    # ── reads ────────────────────────────────────────────────────────────────

    def get_current_user(self):
        return self._get(f"get_user_by_email&email={urllib.parse.quote(self.config.user)}")

    def get_projects(self):
        return self._get_all("get_projects", "projects")

    def get_project(self, project_id=None):
        return self._get(f"get_project/{self._project(project_id)}")

    def get_suites(self, project_id=None):
        return self._get_all(f"get_suites/{self._project(project_id)}", "suites")

    def get_sections(self, project_id=None, suite_id=None):
        endpoint = f"get_sections/{self._project(project_id)}"
        suite_id = suite_id or self.config.suite_id
        if suite_id:
            endpoint += f"&suite_id={suite_id}"
        return self._get_all(endpoint, "sections")

    def get_cases(self, project_id=None, suite_id=None):
        endpoint = f"get_cases/{self._project(project_id)}"
        suite_id = suite_id or self.config.suite_id
        if suite_id:
            endpoint += f"&suite_id={suite_id}"
        return self._get_all(endpoint, "cases")

    def find_case_by_title(self, title, project_id=None, suite_id=None):
        """Dedup helper — exact, case-insensitive title match."""
        wanted = title.strip().lower()
        for case in self.get_cases(project_id, suite_id):
            if case.get("title", "").strip().lower() == wanted:
                return case
        return None

    # ── writes ───────────────────────────────────────────────────────────────

    def create_suite(self, name, description="", project_id=None):
        return self._post(
            f"add_suite/{self._project(project_id)}",
            {"name": name, "description": description},
        )

    def create_section(self, name, suite_id=None, parent_id=None, project_id=None):
        payload = {"name": name, "suite_id": suite_id or self.config.suite_id}
        if parent_id:
            payload["parent_id"] = parent_id
        return self._post(f"add_section/{self._project(project_id)}", payload)

    def create_case(self, section_id, title, steps=None, expected=None, **fields):
        payload = {"title": title}
        if steps:
            payload["custom_steps"] = steps
        if expected:
            payload["custom_expected"] = expected
        payload.update(fields)
        return self._post(f"add_case/{section_id}", payload)

    def update_case(self, case_id, **fields):
        return self._post(f"update_case/{case_id}", fields)

    def create_run(self, name, case_ids=None, suite_id=None, project_id=None):
        payload = {"name": name, "suite_id": suite_id or self.config.suite_id}
        if case_ids:
            payload["include_all"] = False
            payload["case_ids"] = list(case_ids)
        else:
            payload["include_all"] = True
        return self._post(f"add_run/{self._project(project_id)}", payload)

    def add_result(self, run_id, case_id, status, comment="", elapsed=None):
        payload = {"status_id": self._status(status), "comment": comment}
        if elapsed:
            payload["elapsed"] = elapsed
        return self._post(f"add_result_for_case/{run_id}/{case_id}", payload)

    def add_results(self, run_id, results):
        """results: [{"case_id": 1, "status": "passed", "comment": "..."}, ...]"""
        payload = [
            {
                "case_id": r["case_id"],
                "status_id": self._status(r["status"]),
                "comment": r.get("comment", ""),
                **({"elapsed": r["elapsed"]} if r.get("elapsed") else {}),
            }
            for r in results
        ]
        return self._post(f"add_results_for_cases/{run_id}", {"results": payload})

    def close_run(self, run_id):
        return self._post(f"close_run/{run_id}", {})

    # ── internals ────────────────────────────────────────────────────────────

    def _project(self, project_id):
        project_id = project_id or self.config.project_id
        if not project_id:
            raise TestRailError(
                "No project id — set TESTRAIL_PROJECT_ID in cs-testcase/.env "
                "or pass project_id explicitly."
            )
        return project_id

    @staticmethod
    def _status(status):
        if isinstance(status, int):
            return status
        key = str(status).strip().lower()
        if key not in STATUS_IDS:
            raise TestRailError(
                f"Unknown status {status!r}; expected one of {sorted(STATUS_IDS)}."
            )
        return STATUS_IDS[key]
