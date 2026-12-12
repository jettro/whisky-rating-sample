from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """A taster. The id identifies the user across packages."""

    id: str
    name: str
