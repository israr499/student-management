#!/usr/bin/env python3
"""Make a small, visible source-code change for the update demonstration."""

import argparse
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="Release number, for example 1.2.0")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("Use three numbers separated by dots, for example 1.2.0.")
    path = Path(__file__).resolve().parents[1] / "app" / "version.py"
    original = path.read_text(encoding="utf-8")
    updated, count = re.subn(
        r'^APP_VERSION = "[0-9]+\.[0-9]+\.[0-9]+"$',
        f'APP_VERSION = "{args.version}"',
        original,
        flags=re.MULTILINE,
    )
    if count != 1:
        raise SystemExit("Expected exactly one APP_VERSION declaration in app/version.py.")
    path.write_text(updated, encoding="utf-8")
    print(f"Updated app/version.py to {args.version}. Rebuild and recreate the container to deploy it.")


if __name__ == "__main__":
    main()

