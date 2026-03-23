"""Sponsorships module for Street Race Manager.

This module is intentionally self-contained and does not depend on other modules.
It models corporate sponsorship contracts that reward the crew with a cash bonus
after achieving a target number of race wins.

The integration layer can later connect the win events to a results system and
apply payouts to an inventory/cash system. For now, this module only tracks win
progress and returns a payout value when a contract is fulfilled.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


class SponsorshipError(Exception):
    """Base exception for sponsorship-related errors."""


class SponsorNotFoundError(SponsorshipError, KeyError):
    """Raised when a requested sponsor does not exist."""


class DuplicateSponsorError(SponsorshipError, ValueError):
    """Raised when attempting to add a duplicate sponsor."""


class InvalidSponsorError(SponsorshipError, ValueError):
    """Raised when sponsor inputs are invalid."""


class NoActiveSponsorError(SponsorshipError, RuntimeError):
    """Raised when an operation requires an active sponsor contract."""


@dataclass(frozen=True)
class Sponsor:
    """Represents a sponsorship contract.

    Attributes:
        name: Unique sponsor name.
        target_wins: Number of wins required to fulfill the contract (positive integer).
        bonus_payout: Cash amount paid when the contract is fulfilled (non-negative integer).
    """

    name: str
    target_wins: int
    bonus_payout: int


class SponsorshipManager:
    """Manages available sponsors and a single active sponsorship contract.

    Sponsors are defined and stored in-memory. At any time, at most one sponsor
    contract can be active. Calling `record_win()` increments progress for the
    active contract and returns the payout amount when the target is reached.

    This module does not import Results or Inventory; it only returns the payout
    value for the integration script to apply.
    """

    def __init__(self) -> None:
        self._sponsors_by_name: Dict[str, Sponsor] = {}
        self._active_sponsor_name: Optional[str] = None
        self._wins_progress: int = 0

    # ----------------------------
    # Sponsors
    # ----------------------------

    def add_sponsor(self, name: str, target_wins: int, bonus_payout: int) -> Sponsor:
        """Add a sponsor definition to the registry.

        Args:
            name: Sponsor name (unique, non-empty).
            target_wins: Wins required to fulfill the contract (positive integer).
            bonus_payout: Payout when fulfilled (non-negative integer).

        Returns:
            The created `Sponsor`.

        Raises:
            InvalidSponsorError: If inputs are invalid.
            DuplicateSponsorError: If sponsor already exists.
        """
        sponsor_name = (name or "").strip()
        if not sponsor_name:
            raise InvalidSponsorError("Sponsor name must be a non-empty string")

        if not isinstance(target_wins, int) or target_wins <= 0:
            raise InvalidSponsorError("target_wins must be a positive integer")

        if not isinstance(bonus_payout, int) or bonus_payout < 0:
            raise InvalidSponsorError("bonus_payout must be a non-negative integer")

        if sponsor_name in self._sponsors_by_name:
            raise DuplicateSponsorError(f"Sponsor already exists: {sponsor_name}")

        sponsor = Sponsor(name=sponsor_name, target_wins=target_wins, bonus_payout=bonus_payout)
        self._sponsors_by_name[sponsor_name] = sponsor
        return sponsor

    def get_sponsor(self, name: str) -> Sponsor:
        """Return a sponsor definition by name."""
        sponsor_name = (name or "").strip()
        if not sponsor_name:
            raise InvalidSponsorError("Sponsor name must be a non-empty string")

        try:
            return self._sponsors_by_name[sponsor_name]
        except KeyError as exc:
            raise SponsorNotFoundError(f"Sponsor not found: {sponsor_name}") from exc

    # ----------------------------
    # Contract lifecycle
    # ----------------------------

    def sign_sponsor(self, sponsor_name: str) -> Sponsor:
        """Activate a sponsor contract and reset win progress.

        Args:
            sponsor_name: Name of an existing sponsor.

        Returns:
            The activated `Sponsor`.

        Raises:
            SponsorNotFoundError: If the sponsor does not exist.
            InvalidSponsorError: If sponsor_name is blank.
        """
        sponsor = self.get_sponsor(sponsor_name)
        self._active_sponsor_name = sponsor.name
        self._wins_progress = 0
        return sponsor

    def record_win(self) -> int:
        """Record a win towards the active sponsor contract.

        Returns:
            The payout amount if the contract is fulfilled by this win; otherwise 0.

        Raises:
            NoActiveSponsorError: If no sponsor contract is active.
        """
        sponsor = self.active_sponsor
        if sponsor is None:
            raise NoActiveSponsorError("No active sponsor contract")

        self._wins_progress += 1

        if self._wins_progress >= sponsor.target_wins:
            payout = sponsor.bonus_payout
            self._active_sponsor_name = None
            self._wins_progress = 0
            return payout

        return 0

    # ----------------------------
    # Introspection
    # ----------------------------

    @property
    def active_sponsor(self) -> Optional[Sponsor]:
        """Return the currently active sponsor, or None if no contract is active."""
        if self._active_sponsor_name is None:
            return None
        return self._sponsors_by_name.get(self._active_sponsor_name)

    @property
    def wins_progress(self) -> int:
        """Return the current win progress towards the active sponsor contract."""
        return int(self._wins_progress)
