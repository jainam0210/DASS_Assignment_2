"""Garage Upgrades module for Street Race Manager.

This module is intentionally self-contained and does not depend on other modules.
It provides a small catalog of performance upgrades that can be purchased for a
car using cash.

The integration layer can later connect car identifiers to an inventory system
and apply the returned stat boosts to the car's stored attributes. For now, this
module only:
- validates purchases against a provided `current_cash` value
- returns the remaining cash and the stat boost payload
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Mapping, Optional, Union


Identifier = Union[str, int]


class GarageUpgradeError(Exception):
    """Base exception for garage-upgrade related errors."""


class UpgradeNotFoundError(GarageUpgradeError, KeyError):
    """Raised when an upgrade is not present in the catalog."""


class InvalidUpgradeError(GarageUpgradeError, ValueError):
    """Raised when upgrade inputs are invalid."""


class InsufficientCashError(GarageUpgradeError, ValueError):
    """Raised when current_cash is not sufficient to purchase an upgrade."""


@dataclass(frozen=True)
class Upgrade:
    """Represents a purchasable performance upgrade.

    Attributes:
        name: Unique upgrade name.
        cost: Non-negative integer cost.
        stat_boost: Mapping of stat name to integer delta (e.g., {"speed": 10}).
    """

    name: str
    cost: int
    stat_boost: Dict[str, int]


@dataclass(frozen=True)
class PurchaseResult:
    """Represents the result of purchasing an upgrade."""

    car_id: str
    upgrade_name: str
    remaining_cash: int
    stat_boost: Dict[str, int]


class GarageSystem:
    """Provides a catalog of upgrades and validates upgrade purchases.

    This module does not import Inventory or Crew Management. Callers provide
    the current cash value and receive:
    - remaining cash
    - stat boost payload to apply to the car
    """

    def __init__(self, *, catalog: Optional[Mapping[str, Upgrade]] = None) -> None:
        if catalog is None:
            catalog = self._default_catalog()
        self._catalog: Dict[str, Upgrade] = dict(catalog)

    @property
    def catalog(self) -> Dict[str, Upgrade]:
        """Return a shallow copy of the upgrade catalog keyed by upgrade name."""
        return dict(self._catalog)

    def purchase_upgrade(self, car_id: Identifier, upgrade_name: str, current_cash: int) -> PurchaseResult:
        """Attempt to purchase an upgrade for a given car.

        Args:
            car_id: Identifier for the car receiving the upgrade.
            upgrade_name: Name of the upgrade to purchase.
            current_cash: Current available cash (non-negative integer).

        Returns:
            `PurchaseResult` containing remaining cash and stat boost payload.

        Raises:
            InvalidUpgradeError: If inputs are invalid.
            UpgradeNotFoundError: If upgrade_name is not in the catalog.
            InsufficientCashError: If current_cash is less than the upgrade cost.
        """
        car_key = str(car_id).strip()
        if not car_key:
            raise InvalidUpgradeError("car_id must be a non-empty identifier")

        upgrade_key = (upgrade_name or "").strip()
        if not upgrade_key:
            raise InvalidUpgradeError("upgrade_name must be a non-empty string")

        if not isinstance(current_cash, int) or current_cash < 0:
            raise InvalidUpgradeError("current_cash must be a non-negative integer")

        try:
            upgrade = self._catalog[upgrade_key]
        except KeyError as exc:
            raise UpgradeNotFoundError(f"Upgrade not found: {upgrade_key}") from exc

        if current_cash < upgrade.cost:
            raise InsufficientCashError(
                f"Insufficient cash for upgrade '{upgrade.name}': cost={upgrade.cost}, have={current_cash}"
            )

        remaining = current_cash - upgrade.cost
        return PurchaseResult(
            car_id=car_key,
            upgrade_name=upgrade.name,
            remaining_cash=remaining,
            stat_boost=dict(upgrade.stat_boost),
        )

    @staticmethod
    def _default_catalog() -> Dict[str, Upgrade]:
        """Return the default upgrade catalog."""
        upgrades = [
            Upgrade(name="ECU Tune", cost=250, stat_boost={"speed": 10}),
            Upgrade(name="Performance Tires", cost=200, stat_boost={"handling": 12}),
            Upgrade(name="Turbo Kit", cost=500, stat_boost={"speed": 20}),
            Upgrade(name="Lightweight Body", cost=350, stat_boost={"acceleration": 15}),
        ]
        return {u.name: u for u in upgrades}
