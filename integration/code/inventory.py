"""Inventory module for Street Race Manager.

This module provides an in-memory inventory system responsible for tracking:
- Cars (by name, with optional detail dictionaries)
- Spare parts (by name, with integer quantities)
- Tools (by name, with integer quantities)
- Cash balance (float)

The design is intentionally lightweight and self-contained to support
module-by-module development without external dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional


class InventoryError(Exception):
    """Base exception for inventory-related errors."""


class ItemNotFoundError(InventoryError, KeyError):
    """Raised when a requested item does not exist in inventory."""


class DuplicateItemError(InventoryError, ValueError):
    """Raised when attempting to add a duplicate item without overwrite."""


class InvalidQuantityError(InventoryError, ValueError):
    """Raised when quantity/amount inputs are invalid (e.g., non-positive)."""


class InsufficientQuantityError(InventoryError, ValueError):
    """Raised when attempting to remove more than available quantity."""


class InsufficientFundsError(InventoryError, ValueError):
    """Raised when attempting to deduct more cash than available."""


@dataclass(frozen=True)
class InventorySnapshot:
    """Immutable snapshot of inventory state."""

    cars: Dict[str, Dict[str, Any]]
    spare_parts: Dict[str, int]
    tools: Dict[str, int]
    cash_balance: float


class InventorySystem:
    """Tracks cars, spare parts, tools, and cash balance.

    The inventory is stored in-memory using dictionaries:
    - `cars`: maps a car name to a dictionary of details
    - `spare_parts`: maps part name to available quantity
    - `tools`: maps tool name to available quantity

    Cash is tracked as a float to support cents/paise-like values.
    """

    def __init__(self, *, starting_cash: float = 0.0) -> None:
        self._cars: Dict[str, Dict[str, Any]] = {}
        self._spare_parts: Dict[str, int] = {}
        self._tools: Dict[str, int] = {}
        self._cash_balance: float = 0.0

        if starting_cash:
            self.add_cash(starting_cash)

    # ----------------------------
    # Cars
    # ----------------------------

    def add_car(
        self,
        name: str,
        details: Optional[Mapping[str, Any]] = None,
        *,
        overwrite: bool = False,
    ) -> None:
        """Add a car by name.

        Args:
            name: Unique car name key.
            details: Optional mapping of car details (e.g., make/model).
            overwrite: If True, replaces existing car with same name.

        Raises:
            ValueError: If name is empty/blank.
            DuplicateItemError: If car exists and overwrite is False.
        """
        car_name = (name or "").strip()
        if not car_name:
            raise ValueError("Car name must be a non-empty string")

        if not overwrite and car_name in self._cars:
            raise DuplicateItemError(f"Car already exists: {car_name}")

        self._cars[car_name] = dict(details or {})

    def remove_car(self, name: str) -> Dict[str, Any]:
        """Remove and return a car's details by name."""
        car_name = (name or "").strip()
        if not car_name:
            raise ValueError("Car name must be a non-empty string")

        try:
            return self._cars.pop(car_name)
        except KeyError as exc:
            raise ItemNotFoundError(f"Car not found: {car_name}") from exc

    def get_car(self, name: str) -> Dict[str, Any]:
        """Return a copy of a car's details by name."""
        car_name = (name or "").strip()
        if not car_name:
            raise ValueError("Car name must be a non-empty string")

        if car_name not in self._cars:
            raise ItemNotFoundError(f"Car not found: {car_name}")
        return dict(self._cars[car_name])

    def list_cars(self) -> Dict[str, Dict[str, Any]]:
        """Return a shallow copy of all cars."""
        return {name: dict(details) for name, details in self._cars.items()}

    # ----------------------------
    # Spare parts
    # ----------------------------

    def add_spare_part(self, name: str, quantity: int = 1) -> int:
        """Increase available spare part quantity.

        Returns the new quantity.
        """
        part_name = (name or "").strip()
        if not part_name:
            raise ValueError("Spare part name must be a non-empty string")
        if quantity <= 0:
            raise InvalidQuantityError("Quantity must be a positive integer")

        self._spare_parts[part_name] = self._spare_parts.get(part_name, 0) + int(quantity)
        return self._spare_parts[part_name]

    def remove_spare_part(self, name: str, quantity: int = 1) -> int:
        """Decrease available spare part quantity.

        Returns the remaining quantity.
        """
        part_name = (name or "").strip()
        if not part_name:
            raise ValueError("Spare part name must be a non-empty string")
        if quantity <= 0:
            raise InvalidQuantityError("Quantity must be a positive integer")

        if part_name not in self._spare_parts:
            raise ItemNotFoundError(f"Spare part not found: {part_name}")

        remaining = self._spare_parts[part_name] - int(quantity)
        if remaining < 0:
            raise InsufficientQuantityError(
                f"Insufficient quantity for spare part '{part_name}': "
                f"have {self._spare_parts[part_name]}, tried to remove {quantity}"
            )

        if remaining == 0:
            del self._spare_parts[part_name]
        else:
            self._spare_parts[part_name] = remaining

        return remaining

    def get_spare_parts(self) -> Dict[str, int]:
        """Return a copy of all spare parts and their quantities."""
        return dict(self._spare_parts)

    # ----------------------------
    # Tools
    # ----------------------------

    def add_tool(self, name: str, quantity: int = 1) -> int:
        """Increase available tool quantity.

        Returns the new quantity.
        """
        tool_name = (name or "").strip()
        if not tool_name:
            raise ValueError("Tool name must be a non-empty string")
        if quantity <= 0:
            raise InvalidQuantityError("Quantity must be a positive integer")

        self._tools[tool_name] = self._tools.get(tool_name, 0) + int(quantity)
        return self._tools[tool_name]

    def remove_tool(self, name: str, quantity: int = 1) -> int:
        """Decrease available tool quantity.

        Returns the remaining quantity.
        """
        tool_name = (name or "").strip()
        if not tool_name:
            raise ValueError("Tool name must be a non-empty string")
        if quantity <= 0:
            raise InvalidQuantityError("Quantity must be a positive integer")

        if tool_name not in self._tools:
            raise ItemNotFoundError(f"Tool not found: {tool_name}")

        remaining = self._tools[tool_name] - int(quantity)
        if remaining < 0:
            raise InsufficientQuantityError(
                f"Insufficient quantity for tool '{tool_name}': "
                f"have {self._tools[tool_name]}, tried to remove {quantity}"
            )

        if remaining == 0:
            del self._tools[tool_name]
        else:
            self._tools[tool_name] = remaining

        return remaining

    def get_tools(self) -> Dict[str, int]:
        """Return a copy of all tools and their quantities."""
        return dict(self._tools)

    # ----------------------------
    # Cash
    # ----------------------------

    @property
    def cash_balance(self) -> float:
        """Current cash balance."""
        return float(self._cash_balance)

    def add_cash(self, amount: float) -> float:
        """Add cash to the balance.

        Args:
            amount: Positive numeric amount to add.

        Returns:
            The updated cash balance.

        Raises:
            InvalidQuantityError: If amount is not positive.
        """
        if amount <= 0:
            raise InvalidQuantityError("Cash amount to add must be positive")

        self._cash_balance += float(amount)
        return float(self._cash_balance)

    def deduct_cash(self, amount: float) -> float:
        """Deduct cash from the balance.

        Args:
            amount: Positive numeric amount to deduct.

        Returns:
            The updated cash balance.

        Raises:
            InvalidQuantityError: If amount is not positive.
            InsufficientFundsError: If balance would go negative.
        """
        if amount <= 0:
            raise InvalidQuantityError("Cash amount to deduct must be positive")

        amount_f = float(amount)
        if self._cash_balance - amount_f < 0:
            raise InsufficientFundsError(
                f"Insufficient funds: have {self._cash_balance:.2f}, tried to deduct {amount_f:.2f}"
            )

        self._cash_balance -= amount_f
        return float(self._cash_balance)

    # ----------------------------
    # Snapshot
    # ----------------------------

    def snapshot(self) -> InventorySnapshot:
        """Return an immutable snapshot of the inventory state."""
        return InventorySnapshot(
            cars=self.list_cars(),
            spare_parts=self.get_spare_parts(),
            tools=self.get_tools(),
            cash_balance=self.cash_balance,
        )
