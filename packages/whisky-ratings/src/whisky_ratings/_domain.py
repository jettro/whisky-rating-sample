from dataclasses import dataclass


class InvalidRatingError(ValueError):
    """The score is not an integer between 0 and 100 inclusive."""


class DuplicateRatingError(ValueError):
    """The user has already rated this whisky."""


class NoRatingsError(LookupError):
    """No ratings exist for the requested whisky."""


def _validate_score(score: int) -> None:
    # bool is an int subclass, but True is not a meaningful tasting score.
    if type(score) is not int or not 0 <= score <= 100:
        raise InvalidRatingError("Score must be an integer between 0 and 100")


@dataclass(frozen=True)
class Rating:
    """A recorded rating; the constructor and fields are public too."""

    user_id: str
    whisky_id: str
    score: int
    notes: str = ""
    aromas: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _validate_score(self.score)


@dataclass(frozen=True)
class TastingAssessment:
    """An assessment submitted by a consumer, before it becomes a rating."""

    score: int
    notes: str = ""
    aromas: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _validate_score(self.score)
