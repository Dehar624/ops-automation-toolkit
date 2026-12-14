"""Parse authentication logs to summarize failed login attempts by user and source IP."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

FAILED_PATTERNS = [
    re.compile(r"Failed password for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+)"),
    re.compile(r"authentication failure;.*user=(?P<user>\S+).*rhost=(?P<ip>\S+)"),
]


def parse_log_file(log_path: Path) -> tuple[Counter[str], Counter[str], int]:
    """Return counters for failed users and source IPs along with total lines scanned."""
    users: Counter[str] = Counter()
    ips: Counter[str] = Counter()
    lines_scanned = 0

    with log_path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            lines_scanned += 1
            for pattern in FAILED_PATTERNS:
                match = pattern.search(line)
                if match:
                    users[match.group("user")] += 1
                    ips[match.group("ip")] += 1
                    break

    return users, ips, lines_scanned


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Summarize failed authentication attempts from a log file."
    )
    parser.add_argument("log_file", type=Path, help="Path to the log file")
    parser.add_argument(
        "--top", type=int, default=5, help="Number of top users and IPs to display"
    )
    parser.add_argument(
        "--json-out", type=Path, help="Optional path to save a JSON summary report"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview analysis and output path without writing any report file",
    )
    args = parser.parse_args()

    if not args.log_file.is_file():
        raise FileNotFoundError(f"Log file not found: {args.log_file}")

    users, ips, lines_scanned = parse_log_file(args.log_file)

    print(f"Scanned {lines_scanned} lines from '{args.log_file}'.\n")

    print(f"Top {args.top} targeted users:")
    for user, count in users.most_common(args.top):
        print(f"  {user}: {count}")

    print(f"\nTop {args.top} source IPs:")
    for ip, count in ips.most_common(args.top):
        print(f"  {ip}: {count}")

    if args.json_out:
        payload = {
            "source_file": str(args.log_file),
            "lines_scanned": lines_scanned,
            "top_users": dict(users.most_common(args.top)),
            "top_ips": dict(ips.most_common(args.top)),
        }
        if args.dry_run:
            print(f"\n[Dry Run] Would write JSON summary to '{args.json_out}'.")
        else:
            args.json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            print(f"\nSaved JSON summary to '{args.json_out}'.")


if __name__ == "__main__":
    main()
