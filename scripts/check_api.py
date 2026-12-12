"""Compare source trees without requiring tutorial tags in the reader's clone."""

import argparse
from pathlib import Path

from griffe import GriffeLoader, Module, find_breaking_changes

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "examples/releases/1.0.0"
CURRENT = ROOT / "packages/whisky-ratings/src"


def load_api(source: Path) -> Module:
    loader = GriffeLoader(search_paths=[source], allow_inspection=False)
    module = loader.load("whisky_ratings")
    unresolved, _ = loader.resolve_aliases(implicit=False, external=False)
    if unresolved:
        raise RuntimeError(f"Unresolved API aliases: {sorted(unresolved)}")
    return module


def compare(old: Path, new: Path) -> list[str]:
    return [change.explain() for change in find_breaking_changes(load_api(old), load_api(new))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--against", type=Path, default=BASELINE)
    parser.add_argument("--current", type=Path, default=CURRENT)
    args = parser.parse_args()
    changes = compare(args.against, args.current)
    for change in changes:
        print(change)
    print(f"Detected API breakages: {len(changes)}")
    raise SystemExit(bool(changes))


if __name__ == "__main__":
    main()
