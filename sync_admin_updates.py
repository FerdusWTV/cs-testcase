"""Push an Admin Panel case drop into TestRail (Connect Studio, suite 7).

Idempotent: sections are resolved by their full path and reused when they already
exist, and cases are matched on (section, title) so a re-run updates the steps
rather than creating a duplicate.

    .\\venv\\Scripts\\python cs-testcase\\sync_admin_updates.py --dry-run
    .\\venv\\Scripts\\python cs-testcase\\sync_admin_updates.py
    .\\venv\\Scripts\\python cs-testcase\\sync_admin_updates.py --cases admin_october_cases
"""

import argparse
import importlib
import sys
from html import escape

from testrail_client import TestRailClient

# Matches the rest of the Admin Panel suite: Test Case (Text) template, Other
# type, Medium priority.
TEMPLATE_ID = 1
TYPE_ID = 7
PRIORITY_ID = 2


def to_html(text):
    """TestRail stores these fields as HTML; keep line breaks as paragraphs."""
    if not text:
        return None
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return "".join(f"<p>{escape(line)}</p>" for line in lines)


def resolve_sections(client, CASES, SUITE_ID, dry_run):
    """Return {path tuple: section_id}, creating any missing level of the path."""
    existing = client.get_sections(project_id=2, suite_id=SUITE_ID)
    by_parent_name = {(s.get("parent_id"), s["name"]): s["id"] for s in existing}
    resolved = {}
    next_fake_id = [-1]

    def ensure(path):
        parent_id = None
        for depth, name in enumerate(path):
            key = (parent_id, name)
            section_id = by_parent_name.get(key)
            if section_id is None:
                label = " > ".join(path[: depth + 1])
                if dry_run:
                    section_id = next_fake_id[0]
                    next_fake_id[0] -= 1
                    print(f"  + section  {label}")
                else:
                    section_id = client.create_section(
                        name, suite_id=SUITE_ID, parent_id=parent_id, project_id=2
                    )["id"]
                    print(f"  + section  {label} (id {section_id})")
                by_parent_name[key] = section_id
            parent_id = section_id
        return parent_id

    for path in CASES:
        resolved[path] = ensure(path)
    return resolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="print what would be created or updated, change nothing")
    parser.add_argument("--cases", default="admin_updates_cases",
                        help="module holding CASES and SUITE_ID (default: admin_updates_cases)")
    args = parser.parse_args()
    module = importlib.import_module(args.cases)
    CASES, SUITE_ID = module.CASES, module.SUITE_ID
    # Optional {new title: old title}: retitle an existing case instead of
    # creating a new one beside it.
    RENAMES = {new.strip().lower(): old.strip().lower()
               for new, old in getattr(module, "RENAMES", {}).items()}

    client = TestRailClient()
    total = sum(len(v) for v in CASES.values())
    print(f"Admin Panel sync — suite {SUITE_ID}, {total} case(s) defined"
          f"{' (dry run)' if args.dry_run else ''}\n")

    sections = resolve_sections(client, CASES, SUITE_ID, args.dry_run)

    # (section_id, lower-cased title) -> case, so a re-run updates in place.
    existing_cases = {
        (case["section_id"], case.get("title", "").strip().lower()): case
        for case in client.get_cases(project_id=2, suite_id=SUITE_ID)
    }

    created = updated = 0
    for path, cases in CASES.items():
        section_id = sections[path]
        label = " > ".join(path)
        for title, preconditions, steps, expected in cases:
            fields = {
                "template_id": TEMPLATE_ID,
                "type_id": TYPE_ID,
                "priority_id": PRIORITY_ID,
                "custom_preconds": to_html(preconditions),
                "custom_steps": to_html(steps),
                "custom_expected": to_html(expected),
            }
            key = title.strip().lower()
            existing = existing_cases.get((section_id, key))
            if not existing and key in RENAMES:
                existing = existing_cases.get((section_id, RENAMES[key]))
            if existing:
                updated += 1
                old_title = existing.get("title", "").strip()
                renamed = "" if old_title.lower() == key else f"  (was: {old_title})"
                if args.dry_run:
                    print(f"  ~ update   {label} :: {title}{renamed}")
                else:
                    client.update_case(existing["id"], title=title, **fields)
                    print(f"  ~ update   {label} :: {title}{renamed} (case {existing['id']})")
            else:
                created += 1
                if args.dry_run:
                    print(f"  + case     {label} :: {title}")
                else:
                    case = client.create_case(section_id, title, **fields)
                    print(f"  + case     {label} :: {title} (case {case['id']})")

    print(f"\nDone — {created} created, {updated} updated.")


if __name__ == "__main__":
    sys.exit(main())
