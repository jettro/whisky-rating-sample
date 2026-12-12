"""Build and install wheels outside the workspace, one consumer at a time."""

import os
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args: str, cwd: Path, env: dict[str, str]) -> None:
    subprocess.run(args, cwd=cwd, env=env, check=True)


def main() -> None:
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("VIRTUAL_ENV", None)
    with tempfile.TemporaryDirectory(prefix="whisky-wheels-") as temporary:
        tmp = Path(temporary)
        wheels = tmp / "dist"
        run("uv", "build", "--all-packages", "--wheel", "--out-dir", str(wheels), cwd=ROOT, env=env)
        # Installing each library separately prevents undeclared sibling dependencies
        # from being accidentally supplied by the CLI's dependency graph.
        for distribution, module in [
            ("whisky-users", "whisky_users"),
            ("whisky-catalog", "whisky_catalog"),
            ("whisky-ratings", "whisky_ratings"),
            ("whisky-tasting", "whisky_tasting"),
        ]:
            venv = tmp / distribution
            run("uv", "venv", "--python", sys.executable, str(venv), cwd=tmp, env=env)
            python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            run(
                "uv",
                "pip",
                "install",
                "--python",
                str(python),
                "--no-index",
                "--find-links",
                str(wheels),
                distribution,
                cwd=tmp,
                env=env,
            )
            run("uv", "pip", "check", "--python", str(python), cwd=tmp, env=env)
            probe = (
                "from importlib import import_module; from importlib.resources import files; "
                f"m = import_module('{module}'); "
                "assert files(m).joinpath('py.typed').is_file(); "
                f"print('{distribution}: isolated import and py.typed PASS')"
            )
            run(str(python), "-I", "-c", probe, cwd=tmp, env=env)
            if distribution == "whisky-tasting":
                run(
                    str(python),
                    "-I",
                    "-c",
                    "from whisky_tasting import main; main()",
                    cwd=tmp,
                    env=env,
                )
                run(str(python), "-I", str(ROOT / "examples/legacy_consumer.py"), cwd=tmp, env=env)
                # Run behaviour contracts against installed wheels, without project dev tools.
                run(
                    "uv",
                    "pip",
                    "install",
                    "--python",
                    str(python),
                    f"pytest=={version('pytest')}",
                    cwd=tmp,
                    env=env,
                )
                run(
                    str(python),
                    "-I",
                    "-m",
                    "pytest",
                    "-q",
                    "-W",
                    "error",
                    str(ROOT / "tests"),
                    cwd=tmp,
                    env=env,
                )
    print("Wheel checks passed for all four packages.")


if __name__ == "__main__":
    main()
