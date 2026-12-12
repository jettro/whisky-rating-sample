"""Unchanged v1 consumer. Run with Python's default warning handling."""

from whisky_catalog import Whisky
from whisky_ratings import Rating, RatingBook
from whisky_users import User

user = User("jettro", "Jettro")
whisky = Whisky("heather", "Heather & Honey", "Highlands")
book = RatingBook()
rating = book.rate(user=user, whisky=whisky, score=88, notes="Honey and spice")
assert rating == Rating("jettro", "heather", 88, "Honey and spice")
assert book.average(whisky) == 88.0
print(f"Legacy consumer: {rating.score}/100 - {rating.notes}")
