"""Consumer contracts: use public imports, not private storage or helpers."""

import runpy
from pathlib import Path

import pytest
from whisky_catalog import Whisky
from whisky_ratings import (
    DuplicateRatingError,
    InvalidRatingError,
    NoRatingsError,
    Rating,
    RatingBook,
    TastingAssessment,
)
from whisky_users import User

USER = User("jettro", "Jettro")
WHISKY = Whisky("heather", "Heather & Honey", "Highlands")


@pytest.mark.parametrize("score", [0, 88, 100])
def test_accepted_scores_and_notes(score):
    book = RatingBook()
    rating = book.assess(USER, WHISKY, TastingAssessment(score=score, notes="Honey"))
    assert rating == Rating(USER.id, WHISKY.id, score, "Honey")
    assert book.ratings_for(WHISKY) == (rating,)


@pytest.mark.parametrize("score", [-1, 101, True, 88.5, "88"])
def test_invalid_scores_raise_the_public_exception(score):
    with pytest.raises(InvalidRatingError):
        TastingAssessment(score=score)


def test_direct_rating_construction_also_validates():
    with pytest.raises(InvalidRatingError):
        Rating(USER.id, WHISKY.id, 101)


def test_average_preserves_scale_and_does_not_round():
    book = RatingBook()
    for i, score in enumerate([80, 81, 83]):
        book.assess(User(str(i), "Taster"), WHISKY, TastingAssessment(score))
    assert book.average(WHISKY) == pytest.approx(244 / 3)


def test_average_is_per_whisky():
    other = Whisky("peat", "Peat by the Sea", "Islay")
    book = RatingBook()
    book.assess(USER, WHISKY, TastingAssessment(88))
    book.assess(USER, other, TastingAssessment(40))
    assert book.average(WHISKY) == 88.0


def test_no_ratings_contract():
    book = RatingBook()
    assert book.ratings_for(WHISKY) == ()
    with pytest.raises(NoRatingsError):
        book.average(WHISKY)


def test_duplicate_is_by_identity_and_keeps_original_rating():
    book = RatingBook()
    original = book.assess(USER, WHISKY, TastingAssessment(88))
    with pytest.raises(DuplicateRatingError):
        book.assess(User(USER.id, "New name"), WHISKY, TastingAssessment(70))
    assert book.ratings_for(WHISKY) == (original,)


def test_legacy_adapter_preserves_return_value_and_points_warning_at_caller():
    with pytest.warns(DeprecationWarning, match="removed in 2.0") as recorded:
        rating = RatingBook().rate(user=USER, whisky=WHISKY, score=88, notes="Honey")
    assert rating == Rating(USER.id, WHISKY.id, 88, "Honey")
    assert recorded[0].filename == __file__


def test_legacy_adapter_preserves_validation():
    with pytest.warns(DeprecationWarning), pytest.raises(InvalidRatingError):
        RatingBook().rate(USER, WHISKY, 101)


def test_legacy_and_new_paths_share_duplicate_rules():
    book = RatingBook()
    book.assess(USER, WHISKY, TastingAssessment(88))
    with pytest.warns(DeprecationWarning), pytest.raises(DuplicateRatingError):
        book.rate(USER, WHISKY, 70)


def test_unchanged_legacy_consumer():
    with pytest.warns(DeprecationWarning):
        runpy.run_path(str(Path(__file__).resolve().parents[1] / "examples/legacy_consumer.py"))


def test_new_assessment_records_aroma_tags():
    book = RatingBook()
    rating = book.assess(
        USER, WHISKY, TastingAssessment(score=88, notes="Sweet", aromas=("honey", "vanilla"))
    )
    assert rating.aromas == ("honey", "vanilla")
    assert book.ratings_for(WHISKY)[0].aromas == ("honey", "vanilla")
