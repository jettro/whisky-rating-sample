from dataclasses import dataclass


@dataclass(frozen=True)
class Whisky:
    """A whisky in the catalogue. Names need not be unique; ids must be."""

    id: str
    name: str
    region: str
