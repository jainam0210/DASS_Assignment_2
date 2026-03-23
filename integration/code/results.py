"""Results module for Street Race Manager.

This module is intentionally self-contained and does not depend on other modules.
It records race outcomes and maintains simple driver rankings based on:
- number of wins
- total prize money awarded

The integration layer can later connect race/driver identifiers to real systems
(e.g., Race Management, Inventory/Cash), but this module only stores identifiers
and computed aggregates.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Union


Identifier = Union[str, int]


class ResultsError(Exception):
    """Base exception for results-related errors."""


class InvalidResultError(ResultsError, ValueError):
    """Raised when a result payload is invalid."""


@dataclass(frozen=True)
class RaceResult:
    """Represents the outcome of a single race.

    Attributes:
        race_id: Identifier for the race (string/integer, stored as string).
        winner_id: Identifier for the winning driver (string/integer, stored as string).
        prize_awarded: Non-negative prize money awarded to the winner.
    """

    race_id: str
    winner_id: str
    prize_awarded: int


@dataclass(frozen=True)
class DriverRanking:
    """Aggregate ranking stats for a driver."""

    driver_id: str
    wins: int
    total_prize_money: int


class ResultsSystem:
    """Records race results and tracks driver rankings.

    All state is stored in-memory:
    - A history list of `RaceResult` objects.
    - Per-driver aggregates for wins and prize money.

    This module does not validate that race_id/winner_id exist elsewhere.
    """

    def __init__(self) -> None:
        self._history: List[RaceResult] = []
        self._wins_by_driver: Dict[str, int] = {}
        self._prize_by_driver: Dict[str, int] = {}

    def record_result(self, race_id: Identifier, winner_id: Identifier, prize_money: int) -> RaceResult:
        """Record a race result and update driver aggregates.

        Args:
            race_id: Identifier of the race (string or integer).
            winner_id: Identifier of the winning driver (string or integer).
            prize_money: Prize awarded to the winner (non-negative integer).

        Returns:
            The created `RaceResult`.

        Raises:
            InvalidResultError: If identifiers are empty or prize_money is invalid.
        """
        race_key = str(race_id).strip()
        winner_key = str(winner_id).strip()

        if not race_key:
            raise InvalidResultError("race_id must be a non-empty identifier")
        if not winner_key:
            raise InvalidResultError("winner_id must be a non-empty identifier")
        if not isinstance(prize_money, int) or prize_money < 0:
            raise InvalidResultError("prize_money must be a non-negative integer")

        result = RaceResult(race_id=race_key, winner_id=winner_key, prize_awarded=prize_money)
        self._history.append(result)

        self._wins_by_driver[winner_key] = self._wins_by_driver.get(winner_key, 0) + 1
        self._prize_by_driver[winner_key] = self._prize_by_driver.get(winner_key, 0) + prize_money

        return result

    def history(self) -> Sequence[RaceResult]:
        """Return a read-only view of recorded results."""
        return tuple(self._history)

    def get_driver_ranking(self, driver_id: Identifier) -> DriverRanking:
        """Return aggregate ranking stats for a single driver."""
        driver_key = str(driver_id).strip()
        if not driver_key:
            raise InvalidResultError("driver_id must be a non-empty identifier")

        return DriverRanking(
            driver_id=driver_key,
            wins=self._wins_by_driver.get(driver_key, 0),
            total_prize_money=self._prize_by_driver.get(driver_key, 0),
        )

    def list_rankings(self, *, sort_by: str = "wins", descending: bool = True) -> List[DriverRanking]:
        """List rankings for all drivers.

        Args:
            sort_by: Either "wins" or "total_prize_money".
            descending: If True, sorts high-to-low.

        Returns:
            List of `DriverRanking` objects.

        Raises:
            InvalidResultError: If sort_by is not supported.
        """
        if sort_by not in {"wins", "total_prize_money"}:
            raise InvalidResultError("sort_by must be 'wins' or 'total_prize_money'")

        driver_ids = set(self._wins_by_driver) | set(self._prize_by_driver)
        rankings = [self.get_driver_ranking(driver_id) for driver_id in driver_ids]

        key_fn = (lambda r: r.wins) if sort_by == "wins" else (lambda r: r.total_prize_money)
        rankings.sort(key=key_fn, reverse=descending)
        return rankings

    def total_prize_awarded(self) -> int:
        """Return the total prize money awarded across all recorded results."""
        return sum(r.prize_awarded for r in self._history)

    def results_for_race(self, race_id: Identifier) -> List[RaceResult]:
        """Return all recorded results matching a given race_id."""
        race_key = str(race_id).strip()
        if not race_key:
            raise InvalidResultError("race_id must be a non-empty identifier")

        return [r for r in self._history if r.race_id == race_key]

    def last_result(self) -> Optional[RaceResult]:
        """Return the most recently recorded result, if any."""
        return self._history[-1] if self._history else None
