# Tutorial release stages

These versions describe the runnable example, not published PyPI releases.

## 1.1.0 — current ratings package

- Add TastingAssessment and RatingBook.assess(), including optional aroma tags.
- Add Rating.aromas with an empty-tuple default; existing constructor calls remain valid.
- Move internal models from _models.py to _domain.py; preserve package-root imports.
- Deprecate RatingBook.rate(); preserve its signature, results, validation and duplicate rules.
- Emit DeprecationWarning with a replacement and planned removal in 2.0.

## 1.0.0 — executable baseline

- Export User and Whisky from their own packages.
- Export Rating, RatingBook and the three public rating exceptions.
- Record integer 0..100 scores, notes and unrounded averages.

## 2.0.0 — temporary candidate only

The scenario runner removes rate() from a copy of 1.1. It is not the installed package.
Consumers must migrate to assess() before using this candidate. A real release would
also update version metadata and dependency ranges, communicate a support window,
and test supported consumers. The tutorial does not publish this candidate.
