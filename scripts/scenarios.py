"""Run old consumer code against 1.0, 1.1, and temporary breaking candidates."""

import ast
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check_api import BASELINE, CURRENT, ROOT, compare


def candidate(destination: Path, *, remove_rate: bool = False, change_scale: bool = False) -> Path:
    shutil.copytree(CURRENT / "whisky_ratings", destination / "whisky_ratings")
    service = destination / "whisky_ratings/_service.py"
    source = service.read_text()
    if remove_rate:
        tree = ast.parse(source)
        book = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RatingBook")
        method = next(n for n in book.body if isinstance(n, ast.FunctionDef) and n.name == "rate")
        lines = source.splitlines(keepends=True)
        del lines[method.lineno - 1 : method.end_lineno]
        source = "".join(lines)
    if change_scale:
        source = source.replace(
            "return sum(r.score for r in ratings) / len(ratings)",
            "return sum(r.score for r in ratings) / len(ratings) / 100",
        )
    service.write_text(source)
    return destination


def run_consumer(source: Path) -> subprocess.CompletedProcess[str]:
    # The subprocess starts fresh so a previous import cannot hide the selected version.
    env = os.environ.copy()
    env["PYTHONPATH"] = str(source)
    env["PYTHONWARNINGS"] = "ignore::DeprecationWarning"
    return subprocess.run(
        [sys.executable, str(ROOT / "examples/legacy_consumer.py")],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="whisky-migration-") as temporary:
        tmp = Path(temporary)
        v2 = candidate(tmp / "v2", remove_rate=True)
        behaviour = candidate(tmp / "changed-behaviour", change_scale=True)
        for label, source, expected_breaks, expected_success in [
            ("1.0 baseline", BASELINE, 0, True),
            ("1.1 adapter", CURRENT, 0, True),
            ("2.0 removal", v2, 1, False),
            ("Changed average scale", behaviour, 0, False),
        ]:
            changes = compare(BASELINE, source)
            result = run_consumer(source)
            assert len(changes) == expected_breaks, (label, changes)
            assert (result.returncode == 0) == expected_success, (label, result.stderr)
            outcome = "PASS" if expected_success else "FAIL (expected)"
            print(f"{label}: API breakages={len(changes)}, consumer={outcome}")
            if not expected_success:
                expected_error = "AttributeError" if source == v2 else "AssertionError"
                assert expected_error in result.stderr, result.stderr
                print(f"  {result.stderr.strip().splitlines()[-1]}")
    print("All migration scenarios behaved as expected.")


if __name__ == "__main__":
    main()
