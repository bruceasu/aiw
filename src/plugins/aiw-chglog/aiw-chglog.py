#!/usr/bin/env python3
"""Forward the AIW plugin invocation to the standalone changelog updater."""

from pathlib import Path
import subprocess
import sys


def main(argv):
    updater = Path(__file__).resolve().with_name("update_changelog.py")
    try:
        return subprocess.run([sys.executable, str(updater), *argv], check=False).returncode
    except OSError as error:
        print(f"aiw chglog could not start: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
