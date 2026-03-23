"""Shared pytest fixtures for integration scenario tests.

These fixtures are intentionally at the *integration* level:
- they provide system instances (Registration, Crew, Inventory, etc.)
- they do not enforce cross-module business rules (tests/helpers do)

The standalone modules live in integration/code/ and are added to sys.path here.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

CODE_DIR = Path(__file__).resolve().parents[1] / "code"
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from crew_management import CrewManager  # noqa: E402
from garage_upgrades import GarageSystem  # noqa: E402
from inventory import InventorySystem  # noqa: E402
from mission_planning import MissionPlanner  # noqa: E402
from race_management import RaceManager  # noqa: E402
from registration import RegistrationSystem  # noqa: E402
from results import ResultsSystem  # noqa: E402
from sponsorships import SponsorshipManager  # noqa: E402


@pytest.fixture()
def registration() -> RegistrationSystem:
    return RegistrationSystem()


@pytest.fixture()
def crew() -> CrewManager:
    return CrewManager()


@pytest.fixture()
def inventory() -> InventorySystem:
    return InventorySystem(starting_cash=0)


@pytest.fixture()
def races() -> RaceManager:
    return RaceManager()


@pytest.fixture()
def results() -> ResultsSystem:
    return ResultsSystem()


@pytest.fixture()
def missions() -> MissionPlanner:
    return MissionPlanner()


@pytest.fixture()
def sponsors() -> SponsorshipManager:
    return SponsorshipManager()


@pytest.fixture()
def garage() -> GarageSystem:
    return GarageSystem()
