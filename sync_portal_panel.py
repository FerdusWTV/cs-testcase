"""Push the Portal Panel test cases into TestRail (Connect Studio, suite 8).

Idempotent: sections are reused when a section of that name already exists, and
cases are matched on (section, title) so a re-run updates the steps rather than
creating a duplicate.

    .\\venv\\Scripts\\python cs-testcase\\sync_portal_panel.py --dry-run
    .\\venv\\Scripts\\python cs-testcase\\sync_portal_panel.py
"""

import argparse
import sys
from html import escape

from portal_panel_cases import CASES, SUITE_ID
from testrail_client import TestRailClient

# Matches the Admin Panel suite: Test Case (Text) template, Other type, Medium
# priority. Keeping them identical means both suites report the same way.
TEMPLATE_ID = 1
TYPE_ID = 7
PRIORITY_ID = 2

SUBSECTIONS = ("Functional", "UI")


def to_html(text):
    """TestRail stores these fields as HTML; keep line breaks as paragraphs."""
    if not text:
        return None
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return "".join(f"<p>{escape(line)}</p>" for line in lines)


def resolve_sections(client, dry_run):
    """Return {(feature, subsection): section_id}, creating what is missing."""
    existing = client.get_sections(suite_id=SUITE_ID)
    by_parent_name = {(s.get("parent_id"), s["name"]): s["id"] for s in existing}
    resolved = {}
    next_fake_id = -1

    for feature in CASES:
        parent_id = by_parent_name.get((None, feature))
        if parent_id is None:
            if dry_run:
                parent_id, next_fake_id = next_fake_id, next_fake_id - 1
                print(f"  + section  {feature}")
            else:
                parent_id = client.create_section(feature, suite_id=SUITE_ID)["id"]
                print(f"  + section  {feature} (id {parent_id})")
            by_parent_name[(None, feature)] = parent_id

        for subsection in SUBSECTIONS:
            if not CASES[feature].get(subsection):
                continue
            child_id = by_parent_name.get((parent_id, subsection))
            if child_id is None:
                if dry_run:
                    child_id, next_fake_id = next_fake_id, next_fake_id - 1
                    print(f"  + section  {feature} > {subsection}")
                else:
                    child_id = client.create_section(
                        subsection, suite_id=SUITE_ID, parent_id=parent_id
                    )["id"]
                    print(f"  + section  {feature} > {subsection} (id {child_id})")
                by_parent_name[(parent_id, subsection)] = child_id
            resolved[(feature, subsection)] = child_id

    return resolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="print what would be created or updated, change nothing")
    args = parser.parse_args()

    client = TestRailClient()
    total = sum(len(v) for f in CASES.values() for v in f.values())
    print(f"Portal Panel sync — suite {SUITE_ID}, {total} case(s) defined"
          f"{' [DRY RUN]' if args.dry_run else ''}\n")

    sections = resolve_sections(client, args.dry_run)

    # (section_id, lowercased title) -> case, so a title may repeat across
    # sections ("Check the page on mobile widths") without colliding.
    existing = {
        (case["section_id"], case["title"].strip().lower()): case
        for case in client.get_cases(suite_id=SUITE_ID)
    }

    created = updated = skipped = 0
    for feature, subsections in CASES.items():
        for subsection, cases in subsections.items():
            section_id = sections[(feature, subsection)]
            for title, preconds, steps, expected in cases:
                fields = {
                    "template_id": TEMPLATE_ID,
                    "type_id": TYPE_ID,
                    "priority_id": PRIORITY_ID,
                    "custom_preconds": to_html(preconds),
                    "custom_steps": to_html(steps),
                    "custom_expected": to_html(expected),
                }
                found = existing.get((section_id, title.strip().lower()))

                if args.dry_run:
                    print(f"  {'~' if found else '+'} {feature} > {subsection}: {title}")
                    created += 0 if found else 1
                    updated += 1 if found else 0
                    continue

                if found:
                    unchanged = all(found.get(k) == v for k, v in fields.items())
                    if unchanged:
                        skipped += 1
                        continue
                    client.update_case(found["id"], **fields)
                    updated += 1
                    print(f"  ~ updated C{found['id']}: {title}")
                else:
                    case = client.create_case(
                        section_id=section_id, title=title,
                        steps=fields["custom_steps"], expected=fields["custom_expected"],
                        template_id=TEMPLATE_ID, type_id=TYPE_ID,
                        priority_id=PRIORITY_ID, custom_preconds=fields["custom_preconds"],
                    )
                    created += 1
                    print(f"  + created C{case['id']}: {title}")

    print(f"\nDone — {created} created, {updated} updated, {skipped} unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
