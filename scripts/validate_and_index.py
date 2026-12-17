"""Validate ADR markdown files and regenerate the ADR index table in README.md."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADR_DIR = ROOT / "docs" / "adr"
README_PATH = ROOT / "README.md"

REQUIRED_SECTIONS = ("## Context", "## Decision", "## Consequences")


def parse_adr(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip() if lines else path.stem

    def extract_meta(key: str, default: str = "Unknown") -> str:
        m = re.search(rf"-\s*\*\*{key}:\*\*\s*(.+)", text)
        return m.group(1).strip() if m else default

    for section in REQUIRED_SECTIONS:
        if section not in text:
            raise ValueError(f"{path.name}: missing required section '{section}'")

    adr_id = path.name.split("-", 1)[0]
    return {
        "id": f"ADR-{adr_id}",
        "title": re.sub(r"^ADR-\d+:\s*", "", title),
        "status": extract_meta("Status"),
        "date": extract_meta("Date"),
        "domain": extract_meta("Domain"),
        "rel_path": f"./docs/adr/{path.name}",
    }


def build_index_table(entries: list[dict[str, str]]) -> str:
    rows = [
        "| ID | Title | Domain | Status | Date |",
        "| :--- | :--- | :--- | :---: | :---: |",
    ]
    for e in entries:
        rows.append(
            f"| `{e['id']}` | [{e['title']}]({e['rel_path']}) | {e['domain']} | `{e['status']}` | {e['date']} |"
        )
    return "<!-- ADR_INDEX:START -->\n" + "\n".join(rows) + "\n<!-- ADR_INDEX:END -->"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail if README index is out of sync")
    args = parser.parse_args()

    adr_files = sorted(
        p for p in ADR_DIR.glob("[0-9][0-9][0-9][0-9]-*.md") if p.name != "0000-template.md"
    )
    if not adr_files:
        print("No ADR files found.", file=sys.stderr)
        return 1

    entries = [parse_adr(p) for p in adr_files]
    new_block = build_index_table(entries)

    readme = README_PATH.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"<!-- ADR_INDEX:START -->.*?<!-- ADR_INDEX:END -->",
        new_block,
        readme,
        flags=re.DOTALL,
    )
    if count == 0:
        print("README.md is missing ADR_INDEX markers.", file=sys.stderr)
        return 1

    if args.check:
        if updated != readme:
            print("README.md ADR index is out of sync. Run python scripts/validate_and_index.py", file=sys.stderr)
            return 1
        print(f"Validated {len(entries)} ADRs cleanly.")
        return 0

    if updated != readme:
        README_PATH.write_text(updated, encoding="utf-8")
        print(f"Updated README.md with {len(entries)} ADRs.")
    else:
        print(f"README.md already up to date ({len(entries)} ADRs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
