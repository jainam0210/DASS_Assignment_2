"""Shared pytest fixtures for integration scenario tests.

These fixtures are intentionally at the *integration* level:
- they provide system instances (Registration, Crew, Inventory, etc.)
- they do not enforce cross-module business rules (tests/helpers do)

The standalone modules live in integration/code/ and are imported via the
`integration.code.*` package path.
"""

from __future__ import annotations

import pytest

from integration.code.crew_management import CrewManager
from integration.code.garage_upgrades import GarageSystem
from integration.code.inventory import InventorySystem
from integration.code.mission_planning import MissionPlanner
from integration.code.race_management import RaceManager
from integration.code.registration import RegistrationSystem
from integration.code.results import ResultsSystem
from integration.code.sponsorships import SponsorshipManager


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
