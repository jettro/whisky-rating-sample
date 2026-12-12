import warnings

from whisky_catalog import Whisky
from whisky_users import User

from ._domain import DuplicateRatingError, NoRatingsError, Rating, TastingAssessment


class RatingBook:
    """In-memory ratings. One rating per (user id, whisky id); no updates."""

    def __init__(self) -> None:
        self._ratings: dict[tuple[str, str], Rating] = {}

    def rate(self, user: User, whisky: Whisky, score: int, *, notes: str = "") -> Rating:
        """Deprecated since 1.1; use assess(). Removed in 2.0."""
        warnings.warn(
            "RatingBook.rate() is deprecated; use assess(user, whisky, "
            "TastingAssessment(score=..., notes=...)); removed in 2.0",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.assess(user, whisky, TastingAssessment(score=score, notes=notes))

    def assess(self, user: User, whisky: Whisky, assessment: TastingAssessment) -> Rating:
        """Record an assessment, preserving the original 0..100 score scale."""
        rating = Rating(
            user.id, whisky.id, assessment.score, assessment.notes, aromas=assessment.aromas
        )
        key = (user.id, whisky.id)
        if key in self._ratings:
            raise DuplicateRatingError("User has already rated this whisky")
        self._ratings[key] = rating
        return rating

    def ratings_for(self, whisky: Whisky) -> tuple[Rating, ...]:
        """Return ratings in insertion order, or an empty tuple."""
        return tuple(r for r in self._ratings.values() if r.whisky_id == whisky.id)

    def average(self, whisky: Whisky) -> float:
        """Return the unrounded arithmetic mean; raise NoRatingsError if empty."""
        ratings = self.ratings_for(whisky)
        if not ratings:
            raise NoRatingsError("No ratings for this whisky")
        return sum(r.score for r in ratings) / len(ratings)
