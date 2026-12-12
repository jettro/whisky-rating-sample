"""A small consumer that only uses the public imports of its libraries."""

from whisky_catalog import Whisky
from whisky_ratings import RatingBook, TastingAssessment
from whisky_users import User

__all__ = ["main"]


def main() -> None:
    """Print a tasting report using fictional whiskies and sample scores."""
    users = (User("jettro", "Jettro"), User("alex", "Alex"))
    whiskies = (
        Whisky("heather", "Heather & Honey", "Highlands"),
        Whisky("peat", "Peat by the Sea", "Islay"),
        Whisky("orchard", "Orchard Cask", "Speyside"),
    )
    scores = ((88, 84), (82, 90), (91, 87))
    notes = ("Honey and a little spice", "Smoke and sea salt", "Apple and vanilla")
    book = RatingBook()
    for whisky, pair, note in zip(whiskies, scores, notes, strict=True):
        for user, score in zip(users, pair, strict=True):
            book.assess(user, whisky, TastingAssessment(score=score, notes=note))
        print(f"{whisky.name}: {book.average(whisky):.1f}/100 ({len(users)} ratings)")
        for rating in book.ratings_for(whisky):
            print(f"  {rating.user_id}: {rating.score} - {rating.notes}")
