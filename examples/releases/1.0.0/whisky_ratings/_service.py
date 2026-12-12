from whisky_catalog import Whisky
from whisky_users import User

from ._models import DuplicateRatingError, NoRatingsError, Rating


class RatingBook:
    """In-memory ratings. One rating per (user id, whisky id); no updates."""

    def __init__(self) -> None:
        self._ratings: dict[tuple[str, str], Rating] = {}

    def rate(self, user: User, whisky: Whisky, score: int, *, notes: str = "") -> Rating:
        """Record a score from 0 to 100 inclusive."""
        rating = Rating(user.id, whisky.id, score, notes)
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
