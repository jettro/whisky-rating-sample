"""A consumer checked separately from the library's own source."""

from typing import assert_type

from whisky_catalog import Whisky
from whisky_ratings import Rating, RatingBook, TastingAssessment
from whisky_users import User

book = RatingBook()
user = User("jettro", "Jettro")
whisky = Whisky("heather", "Heather & Honey", "Highlands")
rating = book.assess(user, whisky, TastingAssessment(score=88, notes="Honey"))
assert_type(rating, Rating)
assert_type(book.average(whisky), float)
assert_type(book.ratings_for(whisky), tuple[Rating, ...])
