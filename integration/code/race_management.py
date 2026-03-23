"""Race management module for Street Race Manager.

This module is intentionally self-contained and does not depend on other modules.
It provides lightweight in-memory models and operations for:
- Creating races
- Tracking race entries (driver_id, car_id) without validating them against external systems

The integration layer can later connect driver/car identifiers to real systems.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Union


Identifier = Union[str, int]


class RaceError(Exception):
    """Base exception for race-management related errors."""


class RaceNotFoundError(RaceError, KeyError):
    """Raised when a race cannot be found."""


class DuplicateRaceError(RaceError, ValueError):
    """Raised when attempting to create a race that already exists."""


class InvalidRaceError(RaceError, ValueError):
    """Raised when race inputs (name/difficulty/prize) are invalid."""


class DuplicateEntryError(RaceError, ValueError):
    """Raised when attempting to enter the same driver+car twice for a race."""


@dataclass(frozen=True)
class Race:
    """Represents a race definition.

    Attributes:
        name: Unique race name.
        difficulty_level: Difficulty rating (positive integer).
        prize_money: Prize for winning (non-negative integer).
    """

    name: str
    difficulty_level: int
    prize_money: int


@dataclass(frozen=True)
class RaceEntry:
    """Represents an entry into a race.

    Note:
        `driver_id` and `car_id` are stored as identifiers only; this module does not
        validate them against other systems.
    """

    race_name: str
    driver_id: str
    car_id: str


class RaceManager:
    """Creates races and records entries.

    All state is stored in-memory. Races are uniquely keyed by `name`.
    Entries are stored per race, in the order they were entered.
    """

    def __init__(self) -> None:
        self._races_by_name: Dict[str, Race] = {}
        self._entries_by_race: Dict[str, List[RaceEntry]] = {}

    # ----------------------------
    # Races
    # ----------------------------

    def create_race(self, name: str, difficulty: int, prize: int) -> Race:
        """Create and store a new race.

        Args:
            name: Race name (unique, non-empty).
            difficulty: Difficulty level (positive integer).
            prize: Prize money (non-negative integer).

        Returns:
            The created `Race` instance.

        Raises:
            InvalidRaceError: If inputs are invalid.
            DuplicateRaceError: If a race with the same name already exists.
        """
        race_name = (name or "").strip()
        if not race_name:
            raise InvalidRaceError("Race name must be a non-empty string")

        if not isinstance(difficulty, int) or difficulty <= 0:
            raise InvalidRaceError("difficulty must be a positive integer")

        if not isinstance(prize, int) or prize < 0:
            raise InvalidRaceError("prize must be a non-negative integer")

        if race_name in self._races_by_name:
            raise DuplicateRaceError(f"Race already exists: {race_name}")

        race = Race(name=race_name, difficulty_level=difficulty, prize_money=prize)
        self._races_by_name[race_name] = race
        self._entries_by_race.setdefault(race_name, [])
        return race

    def get_race(self, name: str) -> Race:
        """Fetch a race by name."""
        race_name = (name or "").strip()
        if not race_name:
            raise InvalidRaceError("Race name must be a non-empty string")

        try:
            return self._races_by_name[race_name]
        except KeyError as exc:
            raise RaceNotFoundError(f"Race not found: {race_name}") from exc

    def list_races(self) -> List[Race]:
        """Return all races in insertion order."""
        return list(self._races_by_name.values())

    # ----------------------------
    # Entries
    # ----------------------------

    def enter_race(self, race_name: str, driver_id: Identifier, car_id: Identifier) -> RaceEntry:
        """Enter a driver and car into a race.

        Args:
            race_name: Target race name.
            driver_id: Driver identifier (string or integer).
            car_id: Car identifier (string or integer).

        Returns:
            The created `RaceEntry`.

        Raises:
            RaceNotFoundError: If the race does not exist.
            InvalidRaceError: If any provided identifier is empty.
            DuplicateEntryError: If the same (driver_id, car_id) is already entered.
        """
        race = self.get_race(race_name)

        driver = str(driver_id).strip()
        car = str(car_id).strip()

        if not driver:
            raise InvalidRaceError("driver_id must be a non-empty identifier")
        if not car:
            raise InvalidRaceError("car_id must be a non-empty identifier")

        entries = self._entries_by_race.setdefault(race.name, [])
        if any(e.driver_id == driver and e.car_id == car for e in entries):
            raise DuplicateEntryError(
                f"Duplicate entry for race '{race.name}': driver_id={driver!r}, car_id={car!r}"
            )

        entry = RaceEntry(race_name=race.name, driver_id=driver, car_id=car)
        entries.append(entry)
        return entry

    def list_entries(self, race_name: Optional[str] = None) -> List[RaceEntry]:
        """List entries for a race or for all races.

        Args:
            race_name: If provided, returns entries for that specific race.

        Returns:
            A list of `RaceEntry` instances.

        Raises:
            RaceNotFoundError: If `race_name` is provided but the race does not exist.
        """
        if race_name is None:
            all_entries: List[RaceEntry] = []
            for entries in self._entries_by_race.values():
                all_entries.extend(entries)
            return all_entries

        race = self.get_race(race_name)
        return list(self._entries_by_race.get(race.name, []))

    def get_entries_view(self) -> Dict[str, Sequence[RaceEntry]]:
        """Return a read-only view of entries keyed by race name."""
        return {name: tuple(entries) for name, entries in self._entries_by_race.items()}
