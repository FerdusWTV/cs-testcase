r"""Verify the TestRail credentials in cs-testcase/.env.

    .\venv\Scripts\python cs-testcase\check_connection.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from testrail_client import TestRailClient, TestRailError  # noqa: E402


def main():
    try:
        client = TestRailClient()
    except RuntimeError as exc:
        print(f"[config] {exc}")
        return 1

    print(f"Tenant : {client.config.url}")
    print(f"User   : {client.config.user}")

    try:
        user = client.get_current_user()
        # Windows consoles default to cp1252, so keep this output plain ASCII.
        print(f"Auth   : OK - {user.get('name')} (id {user.get('id')})")

        projects = client.get_projects()
        print(f"\nProjects visible ({len(projects)}):")
        for project in projects:
            marker = " <- TESTRAIL_PROJECT_ID" if project["id"] == client.config.project_id else ""
            print(f"  {project['id']:>5}  {project['name']}{marker}")

        if client.config.project_id:
            suites = client.get_suites()
            print(f"\nSuites in project {client.config.project_id} ({len(suites)}):")
            # Multi-suite projects require a suite_id on get_cases, so count per suite.
            for suite in suites:
                marker = " <- TESTRAIL_SUITE_ID" if suite["id"] == client.config.suite_id else ""
                try:
                    count = len(client.get_cases(suite_id=suite["id"]))
                    cases = f"{count} case(s)"
                except TestRailError as exc:
                    cases = f"case count unavailable ({exc})"
                print(f"  {suite['id']:>5}  {suite['name']:<20} {cases}{marker}")

            if not client.config.suite_id:
                print(
                    "\nTESTRAIL_SUITE_ID is blank. This project is multi-suite, so pick "
                    "one of the ids above and add it to .env before syncing cases."
                )
        else:
            print("\nTESTRAIL_PROJECT_ID not set — pick an id above and add it to .env.")
    except TestRailError as exc:
        print(f"\n[error] {exc}")
        print(
            "\nHints: 401 -> wrong user/API key (regenerate under My Settings -> API Keys), "
            "403 -> API disabled in Site Settings, 404 -> wrong project id, "
            "unreachable -> connect the VPN."
        )
        return 1

    print("\nConnection OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
