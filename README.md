# Whisky rating: a Python public API sample

A small uv workspace for the blog post **Your Python public API is a promise**.
Four installable packages, three fictional whiskies, two tasters, and a public API
that evolves without immediately breaking existing consumers. No services or API keys.

## Run it

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then:

```bash
git clone https://github.com/jettro/whisky-rating-sample.git
cd whisky-rating-sample
uv sync --locked --all-packages
make demo
make check
make wheels
```

If you received the prepared source folder rather than a clone, run these commands
from that folder starting at `uv sync`. The source has to be committed and pushed
before a fresh GitHub clone will contain it.

The local run was verified with Python 3.12.14, uv 0.12.15, pytest 9.2.0,
Ruff 0.17.7, mypy 2.4.1 and griffelib 2.4.1. The lockfile records exact development
dependencies. Hatchling builds the distributions; build dependencies are resolved
separately from uv.lock. CI is configured for Python 3.12, 3.13 and 3.14 on Linux;
only Python 3.12 on macOS was run locally.

## Packages

| Distribution | Import | Direct runtime dependencies |
| --- | --- | --- |
| whisky-users 1.0.0 | whisky_users | None |
| whisky-catalog 1.0.0 | whisky_catalog | None |
| whisky-ratings 1.1.0 | whisky_ratings | users, catalog |
| whisky-tasting 1.0.0 | whisky_tasting | users, catalog, ratings |

Each package has `pyproject.toml`, `src/<import_name>/__init__.py`, private modules,
and a `py.typed` marker. Domain code uses only the standard library and sibling packages.
`__all__` and the README define supported imports; underscores communicate private
implementation details. These conventions do not make private imports inaccessible.

The supported ratings imports are:

```python
from whisky_ratings import (
    DuplicateRatingError,
    InvalidRatingError,
    NoRatingsError,
    Rating,
    RatingBook,
    TastingAssessment,
)
```

Use `User` from `whisky_users` and `Whisky` from `whisky_catalog`. Constructors and
fields of exported dataclasses are also public. This sample promises import and
in-process behaviour compatibility, not pickle compatibility, subclass extension
hooks, or exact exception message text. User and whisky ids are supplied by the
caller; there is no persistence layer or identity registry.

## Rating contract

- Scores are integers from 0 to 100 inclusive. Boolean, float and string values are rejected.
- Invalid scores raise `InvalidRatingError`, including direct `Rating` construction.
- One rating per user id and whisky id; a duplicate raises `DuplicateRatingError`.
- `ratings_for(whisky)` returns a tuple in insertion order, empty when there are no ratings.
- `average(whisky)` returns an unrounded arithmetic mean on the same 0..100 scale.
- An empty average raises `NoRatingsError`.
- `assess(user, whisky, TastingAssessment(...))` supports notes and optional aroma tags.
- `rate(user, whisky, score, *, notes="")` retains v1 calling conventions and results,
  emits `DeprecationWarning` since 1.1, and is planned for removal in 2.0.
- New `Rating.aromas` defaults to an empty tuple, keeping old constructor calls valid.

The demo prints 86.0, 86.0 and 89.0 for the three whiskies. These are sample scores,
not recommendations or real tasting results.

## Follow the migration

```bash
make api
make scenarios
uv run --locked python -W default examples/legacy_consumer.py
```

`examples/releases/1.0.0/whisky_ratings` is an executable, frozen baseline. Its models
live in `_models.py`. Current 1.1 code moves them to `_domain.py`, preserves root
re-exports, and introduces `TastingAssessment` and `assess` alongside the old method.
The old consumer in `examples/legacy_consumer.py` remains unchanged.

`make scenarios` copies current source into temporary directories and creates two
candidates: a 2.0 version without `rate`, and a version with a silently changed average
scale. It checks Griffe's results and runs the old consumer in a fresh subprocess
against each version. The deliberately broken candidates must fail in the expected
way; otherwise the scenario command fails. Working files and Git history are untouched.

Expected scenario summary:

```text
1.0 baseline: API breakages=0, consumer=PASS
1.1 adapter: API breakages=0, consumer=PASS
2.0 removal: API breakages=1, consumer=FAIL (expected)
Changed average scale: API breakages=0, consumer=FAIL (expected)
```

The API comparator uses Griffe's **library** package, `griffelib`; the Python import
remains `griffe`. It checks the ratings package against the frozen baseline by default:

```bash
uv run --locked python scripts/check_api.py --against examples/releases/1.0.0
```

In production use the last published release as the baseline, not a fixture you edit
together with the implementation. Apply the same check to every published API.
Neither Griffe nor type checking proves behavioural compatibility.

## What the checks do

`make check` runs linting, formatting, strict typing of libraries and a consumer,
18 public contract tests, a narrow workspace dependency/import check, API comparison,
and all migration scenarios. Unexpected warnings fail pytest; tests that exercise
the compatibility adapter explicitly assert its warning.

`make wheels` builds four wheels in a temporary directory, creates one fresh
environment per distribution, installs with `--no-index --find-links`, verifies
dependency metadata and `py.typed`, runs the CLI and old consumer, and runs all
18 contract tests against installed wheels. It clears `PYTHONPATH`, runs Python
in isolated mode and uses a working directory outside the source tree. pytest is
installed only after checking that runtime packages work on their own.

`check_dependencies.py` recognises this sample's four distributions and simple `>=`
requirements. It checks direct imports and private cross-package paths. It is not a
general dependency parser or protection against dynamic imports. uv's shared workspace
environment alone does not enforce these boundaries.

## Migrating a consumer

Before (works on 1.0 and 1.1):

```python
rating = book.rate(user, whisky, 88, notes="Honey")
```

After (requires whisky-ratings>=1.1):

```python
from whisky_ratings import TastingAssessment

rating = book.assess(
    user,
    whisky,
    TastingAssessment(score=88, notes="Honey", aromas=("honey", "vanilla")),
)
```

Use a requirement such as `whisky-ratings>=1.1,<2` while adopting the new method.
Only widen the upper bound to allow 2.x after testing the new release. A version
range states intended compatibility; it is not evidence that every allowed version
has been tested. A lockfile selects one version and needs deliberate updates.

Deprecation warnings are normally hidden in library code. Run your own application's
tests with `-W error::DeprecationWarning` to find uses you need to migrate. Projects
that already treat warnings as errors need to account for the new warning in 1.1.
A real removal should follow a communicated support window and a migration guide;
the 1.0/1.1/2.0 labels here are tutorial stages, not published releases.
