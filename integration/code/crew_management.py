"""Street Race Manager — Crew Management Module.

This module manages crew roles and skill levels.
It is intentionally standalone and does not enforce any registration prerequisites.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass(frozen=True, slots=True)
class RoleAssignment:
    """A role assignment for a crew member.

    Attributes:
        role: The assigned role (e.g., "driver", "mechanic", "strategist").
        skill_level: Skill level as an integer from 1 to 100 (inclusive).
    """

    role: str
    skill_level: int


class CrewManager:
    """Stores and retrieves role + skill level assignments for crew members."""

    def __init__(self) -> None:
        self._assignments: Dict[str, RoleAssignment] = {}

    def assign_role_and_skill(self, member_id: str, role: str, skill_level: int) -> RoleAssignment:
        """Assign (or update) a member's role and skill level.

        Args:
            member_id: Unique identifier for the crew member (typically a name or ID).
            role: Role to assign.
            skill_level: Integer skill level in the range 1..100.

        Returns:
            The stored `RoleAssignment`.

        Raises:
            TypeError: If `member_id`/`role` are not strings or `skill_level` is not an int.
            ValueError: If `member_id`/`role` are blank or `skill_level` is out of range.
        """

        if not isinstance(member_id, str):
            raise TypeError("member_id must be a string")
        if not isinstance(role, str):
            raise TypeError("role must be a string")
        if not isinstance(skill_level, int):
            raise TypeError("skill_level must be an int")

        normalized_member_id = member_id.strip()
        normalized_role = role.strip()

        if not normalized_member_id:
            raise ValueError("member_id cannot be empty")
        if not normalized_role:
            raise ValueError("role cannot be empty")
        if not (1 <= skill_level <= 100):
            raise ValueError("skill_level must be between 1 and 100")

        assignment = RoleAssignment(role=normalized_role, skill_level=skill_level)
        self._assignments[normalized_member_id] = assignment
        return assignment

    def get_role_and_skill(self, member_id: str) -> RoleAssignment:
        """Retrieve the role assignment for a given member.

        Args:
            member_id: Unique identifier for the crew member.

        Returns:
            The member's `RoleAssignment`.

        Raises:
            TypeError: If `member_id` is not a string.
            KeyError: If the member has no assignment.
            ValueError: If `member_id` is blank.
        """

        if not isinstance(member_id, str):
            raise TypeError("member_id must be a string")

        normalized_member_id = member_id.strip()
        if not normalized_member_id:
            raise ValueError("member_id cannot be empty")

        return self._assignments[normalized_member_id]

    def try_get_role_and_skill(self, member_id: str) -> Optional[RoleAssignment]:
        """Like `get_role_and_skill`, but returns None when not assigned."""

        if not isinstance(member_id, str):
            raise TypeError("member_id must be a string")

        normalized_member_id = member_id.strip()
        if not normalized_member_id:
            raise ValueError("member_id cannot be empty")

        return self._assignments.get(normalized_member_id)

    def is_assigned(self, member_id: str) -> bool:
        """Return True if the member currently has an assignment."""

        if not isinstance(member_id, str):
            raise TypeError("member_id must be a string")

        normalized_member_id = member_id.strip()
        if not normalized_member_id:
            raise ValueError("member_id cannot be empty")

        return normalized_member_id in self._assignments
