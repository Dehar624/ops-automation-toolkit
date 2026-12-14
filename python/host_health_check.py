"""Perform a lightweight host health check for disk space and optional TCP endpoints."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import socket
import sys
from pathlib import Path


def check_disk(path: Path, min_free_gb: float) -> dict[str, object]:
    usage = shutil.disk_usage(path)
    free_gb = round(usage.free / (1024**3), 2)
    total_gb = round(usage.total / (1024**3), 2)
    healthy = free_gb >= min_free_gb
    return {
        "path": str(path.resolve()),
        "free_gb": free_gb,
        "total_gb": total_gb,
        "min_required_gb": min_free_gb,
        "healthy": healthy,
    }


def check_tcp_port(host: str, port: int, timeout: float = 2.0) -> dict[str, object]:
    reachable = False
    error = None
    try:
        with socket.create_connection((host, port), timeout=timeout):
            reachable = True
    except OSError as exc:
        error = str(exc)

    return {
        "host": host,
        "port": port,
        "reachable": reachable,
        "error": error,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check host disk space thresholds and optional TCP endpoints."
    )
    parser.add_argument(
        "--path",
        type=Path,
        default=Path("."),
        help="Filesystem path to check disk space on (default: current directory)",
    )
    parser.add_argument(
        "--min-free-gb",
        type=float,
        default=10.0,
        help="Minimum required free disk space in GB (default: 10.0)",
    )
    parser.add_argument(
        "--check-host",
        help="Optional hostname or IP to test TCP connectivity against",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=443,
        help="TCP port to check when --check-host is provided (default: 443)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )
    args = parser.parse_args()

    disk_status = check_disk(args.path, args.min_free_gb)
    tcp_status = check_tcp_port(args.check_host, args.port) if args.check_host else None

    overall_ok = bool(disk_status["healthy"]) and (
        tcp_status is None or bool(tcp_status["reachable"])
    )

    report = {
        "host": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "disk": disk_status,
        "tcp_check": tcp_status,
        "overall_healthy": overall_ok,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Host: {report['host']} ({report['os']})")
        print(
            f"Disk [{disk_status['path']}]: {disk_status['free_gb']} GB free / "
            f"{disk_status['total_gb']} GB total (min {disk_status['min_required_gb']} GB) -> "
            f"{'OK' if disk_status['healthy'] else 'LOW SPACE'}"
        )
        if tcp_status:
            tcp_label = "REACHABLE" if tcp_status["reachable"] else f"UNREACHABLE ({tcp_status['error']})"
            print(f"TCP [{tcp_status['host']}:{tcp_status['port']}] -> {tcp_label}")
        print(f"Overall Status: {'HEALTHY' if overall_ok else 'WARNING'}")

    sys.exit(0 if overall_ok else 1)


if __name__ == "__main__":
    main()
