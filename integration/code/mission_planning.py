"""Mission Planning module for Street Race Manager.

This module is intentionally self-contained and does not depend on other modules.
It defines missions (e.g., delivery, rescue) and provides logic to validate
whether a set of available crew roles can satisfy a mission's requirements.

Integration can later connect crew-role availability to real crew-management
systems; for now, roles are passed in as plain strings.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


class MissionPlanningError(Exception):
    """Base exception for mission-planning related errors."""


class MissionNotFoundError(MissionPlanningError, KeyError):
    """Raised when a requested mission does not exist."""


class DuplicateMissionError(MissionPlanningError, ValueError):
    """Raised when attempting to add a mission with a duplicate name."""


class InvalidMissionError(MissionPlanningError, ValueError):
    """Raised when mission inputs are invalid."""


@dataclass(frozen=True)
class Mission:
    """Represents a mission definition.

    Attributes:
        name: Unique mission name.
        reward: Non-negative integer reward for completing the mission.
        required_roles: Ordered tuple of required role names.

    Notes:
        - `required_roles` can contain duplicates to represent needing multiple
          crew members of the same role (e.g., ["mechanic", "mechanic"]).
        - Role comparison is case-insensitive; roles are normalized to lowercase.
    """

    name: str
    reward: int
    required_roles: Tuple[str, ...]


@dataclass(frozen=True)
class MissionAttempt:
    """Represents the outcome of attempting to start a mission."""

    mission_name: str
    can_start: bool
    missing_roles: Tuple[str, ...]


class MissionPlanner:
    """Manages missions and validates whether a mission can be started.

    All state is stored in-memory.

    This module does not import or depend on Crew Management. Callers provide
    available crew roles as a list of strings.
    """

    def __init__(self) -> None:
        self._missions_by_name: Dict[str, Mission] = {}

    def add_mission(self, name: str, reward: int, required_roles: Sequence[str]) -> Mission:
        """Create and store a new mission.

        Args:
            name: Mission name (unique, non-empty).
            reward: Non-negative integer reward.
            required_roles: Sequence of required role names.

        Returns:
            The created `Mission`.

        Raises:
            InvalidMissionError: If inputs are invalid.
            DuplicateMissionError: If a mission with the same name exists.
        """
        mission_name = (name or "").strip()
        if not mission_name:
            raise InvalidMissionError("Mission name must be a non-empty string")

        if not isinstance(reward, int) or reward < 0:
            raise InvalidMissionError("reward must be a non-negative integer")

        normalized_roles = self._normalize_roles(required_roles)
        if not normalized_roles:
            raise InvalidMissionError("required_roles must contain at least one role")

        if mission_name in self._missions_by_name:
            raise DuplicateMissionError(f"Mission already exists: {mission_name}")

        mission = Mission(name=mission_name, reward=reward, required_roles=tuple(normalized_roles))
        self._missions_by_name[mission_name] = mission
        return mission

    def remove_mission(self, name: str) -> Mission:
        """Remove and return a mission by name."""
        mission_name = (name or "").strip()
        if not mission_name:
            raise InvalidMissionError("Mission name must be a non-empty string")

        try:
            return self._missions_by_name.pop(mission_name)
        except KeyError as exc:
            raise MissionNotFoundError(f"Mission not found: {mission_name}") from exc

    def get_mission(self, name: str) -> Mission:
        """Return a mission by name."""
        mission_name = (name or "").strip()
        if not mission_name:
            raise InvalidMissionError("Mission name must be a non-empty string")

        try:
            return self._missions_by_name[mission_name]
        except KeyError as exc:
            raise MissionNotFoundError(f"Mission not found: {mission_name}") from exc

    def list_missions(self) -> List[Mission]:
        """Return all missions in insertion order."""
        return list(self._missions_by_name.values())

    def attempt_mission(self, mission_name: str, available_crew_roles: Iterable[str]) -> MissionAttempt:
        """Check whether a mission's required roles are satisfied.

        Args:
            mission_name: Name of the mission to attempt.
            available_crew_roles: Iterable of currently available crew roles.

        Returns:
            `MissionAttempt` containing:
            - can_start: True if requirements are satisfied.
            - missing_roles: a tuple listing any missing roles (including duplicates).

        Raises:
            MissionNotFoundError: If the mission does not exist.
            InvalidMissionError: If available roles contain invalid values.
        """
        mission = self.get_mission(mission_name)

        available = self._normalize_roles(available_crew_roles)
        available_counts = Counter(available)
        required_counts = Counter(mission.required_roles)

        missing: List[str] = []
        for role, needed in required_counts.items():
            have = available_counts.get(role, 0)
            if have < needed:
                missing.extend([role] * (needed - have))

        return MissionAttempt(
            mission_name=mission.name,
            can_start=(len(missing) == 0),
            missing_roles=tuple(missing),
        )

    @staticmethod
    def _normalize_roles(roles: Iterable[str]) -> List[str]:
        """Normalize role names (strip + lowercase) and validate they are non-empty."""
        normalized: List[str] = []
        for role in roles:
            if role is None:
                raise InvalidMissionError("Role values must be non-empty strings")
            role_str = str(role).strip().lower()
            if not role_str:
                raise InvalidMissionError("Role values must be non-empty strings")
            normalized.append(role_str)
        return normalized
