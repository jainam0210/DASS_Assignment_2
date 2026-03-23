"""Integration scenario tests for Street Race Manager.

These tests intentionally exercise *interactions* between multiple modules.
They do not unit-test individual functions in isolation.

Run:
    pytest -q integration/tests/test_integration.py
"""

from __future__ import annotations

import pytest

from integration.tests.integration_helpers import available_roles, enter_race_checked


def test_01_register_assign_driver_and_enter_race_success(registration, crew, races):
    """Test 1: Registration + Crew assignment + Race entry succeeds for driver."""

    # Register + assign driver role
    member = registration.register_member("Aisha", "Driver")
    crew.assign_role_and_skill(member.name, "driver", 80)

    # Create race and enter
    races.create_race("Dockyard Dash", difficulty=2, prize=500)
    enter_race_checked(
        registration=registration,
        crew=crew,
        races=races,
        race_name="Dockyard Dash",
        member_id=member.name,
        car_id="Car-01",
    )

    entries = races.list_entries("Dockyard Dash")
    assert len(entries) == 1
    assert entries[0].driver_id == member.name


def test_02_enter_race_fails_if_not_registered_or_not_driver(registration, crew, races):
    """Test 2: Race entry fails without registration or without driver role."""

    races.create_race("City Circuit", difficulty=1, prize=200)

    # Case A: Not registered -> must fail
    with pytest.raises(ValueError):
        enter_race_checked(
            registration=registration,
            crew=crew,
            races=races,
            race_name="City Circuit",
            member_id="UnregisteredUser",
            car_id="Car-01",
        )

    # Case B: Registered but non-driver -> must fail
    member = registration.register_member("Ben", "Mechanic")
    crew.assign_role_and_skill(member.name, "mechanic", 75)

    with pytest.raises(PermissionError):
        enter_race_checked(
            registration=registration,
            crew=crew,
            races=races,
            race_name="City Circuit",
            member_id=member.name,
            car_id="Car-02",
        )


def test_03_record_result_adds_exact_prize_to_inventory(results, inventory):
    """Test 3: Results prize money is added exactly to Inventory cash."""

    starting_cash = inventory.cash_balance
    prize = 750

    results.record_result(race_id="Harbor Sprint", winner_id="Aisha", prize_money=prize)

    # Integration rule: prize money updates Inventory
    inventory.add_cash(prize)

    assert inventory.cash_balance == starting_cash + prize
    assert results.history()[-1].prize_awarded == prize


def test_04_mission_requires_mechanic_role(registration, crew, missions):
    """Test 4: Mission requires mechanic; fails without, succeeds with mechanic."""

    missions.add_mission(name="Quick Repair", reward=150, required_roles=["mechanic"])

    # No mechanic assigned -> reject
    attempt = missions.attempt_mission("Quick Repair", available_roles(registration, crew))
    assert attempt.can_start is False
    assert "mechanic" in [r.strip().lower() for r in attempt.missing_roles]

    # Register + assign mechanic -> accept
    mech = registration.register_member("Ben", "Mechanic")
    crew.assign_role_and_skill(mech.name, "mechanic", 70)

    attempt2 = missions.attempt_mission("Quick Repair", available_roles(registration, crew))
    assert attempt2.can_start is True
    assert list(attempt2.missing_roles) == []


def test_05_sponsorship_payout_added_to_inventory(sponsors, inventory):
    """Test 5: Sponsorship payout is credited to Inventory after target wins."""

    sponsors.add_sponsor(name="NitroCorp", target_wins=2, bonus_payout=300)
    sponsors.sign_sponsor("NitroCorp")

    starting_cash = inventory.cash_balance

    # First win: no payout yet
    payout1 = sponsors.record_win()
    assert payout1 == 0

    # Second win: payout triggered
    payout2 = sponsors.record_win()
    assert payout2 == 300

    # Integration rule: payout updates Inventory
    inventory.add_cash(payout2)
    assert inventory.cash_balance == starting_cash + 300
