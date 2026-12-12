# Executable release fixture

`1.0.0/whisky_ratings` freezes the original ratings implementation and public imports.
It is tutorial test data, not a second package to maintain. Do not edit this baseline
when changing current code. In a real project use a released Git tag or wheel instead.

The 1.1 implementation moves `_models.py` to `_domain.py`, adds `TastingAssessment`
and `assess`, and retains `rate` as an adapter. The scenario runner creates a temporary
2.0 candidate by removing only `rate` from a copy of the current code. It never edits
working source files or Git history.
