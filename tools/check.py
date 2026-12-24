"""check.py: the repo's one-command check. The pre-commit hook runs this."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    # One process per test file, all at once: they share nothing.
    jobs = [["-m", "pytest", "-q", "-p", "no:cacheprovider", str(f)] for f in sorted((ROOT / "tests").glob("test_*.py"))]
    runs = [subprocess.Popen([sys.executable, "-X", "utf8", *job], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for job in jobs]
    for run in runs:
        sys.stdout.buffer.write(run.communicate()[0])
    sys.exit(not runs or any(run.returncode for run in runs))
