"""Street Race Manager — Registration Module.

This module provides the minimal building blocks for registering new crew members.
It intentionally does not integrate with any other modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True, slots=True)
class CrewMember:
    """A single crew member registered in the system.

    Attributes:
        name: The crew member's name.
        role: The crew member's role (e.g., "Driver", "Mechanic").
    """

    name: str
    role: str


class RegistrationSystem:
    """Registers and stores crew members.

    The system keeps an in-memory registry of crew members keyed by name.
    """

    def __init__(self) -> None:
        self._members_by_name: Dict[str, CrewMember] = {}

    def register_member(self, name: str, role: str) -> CrewMember:
        """Register a new crew member.

        Args:
            name: Crew member's name (must be non-empty after stripping).
            role: Crew member's role (must be non-empty after stripping).

        Returns:
            The newly created `CrewMember` instance.

        Raises:
            ValueError: If `name` or `role` are empty/blank, or if `name` is
                already registered.
            TypeError: If `name` or `role` are not strings.
        """

        if not isinstance(name, str):
            raise TypeError("name must be a string")
        if not isinstance(role, str):
            raise TypeError("role must be a string")

        normalized_name = name.strip()
        normalized_role = role.strip()

        if not normalized_name:
            raise ValueError("name cannot be empty")
        if not normalized_role:
            raise ValueError("role cannot be empty")

        if normalized_name in self._members_by_name:
            raise ValueError(f"member '{normalized_name}' is already registered")

        member = CrewMember(name=normalized_name, role=normalized_role)
        self._members_by_name[normalized_name] = member
        return member

    @property
    def members(self) -> List[CrewMember]:
        """Return all registered members as a new list."""

        return list(self._members_by_name.values())
