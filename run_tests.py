"""Run every supported test suite in isolation, including local skills."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SUITES = ["tests", ".agents/skills/shorts-maker/scripts", ".agents/skills/youtube-strategist/scripts"]


def main():
    failed = []
    for suite in SUITES:
        print(f"\n== {suite} ==", flush=True)
        child = subprocess.run([sys.executable, "-X", "utf8", "-B", "-m", "unittest",
                                "discover", "-b", "-s", suite, "-p", "test_*.py"], cwd=ROOT)
        if child.returncode:
            failed.append(suite)
    if failed:
        print(f"Lỗi ở {', '.join(failed)}")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
