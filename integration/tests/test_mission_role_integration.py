from __future__ import annotations

import pytest

from integration.tests.integration_helpers import assign_role_checked, attempt_mission_with_current_roles


@pytest.mark.parametrize(
    "required_roles, assigned_roles, expected_can_start",
    [
        (['mechanic'], [], False),
        (['driver'], [], False),
        (['driver'], ['driver'], True),
        (['mechanic'], ['mechanic'], True),
        (['driver', 'mechanic'], ['driver'], False),
        (['driver', 'mechanic'], ['mechanic'], False),
        (['driver', 'mechanic'], ['driver', 'mechanic'], True),
        (['mechanic', 'mechanic'], ['mechanic'], False),
        (['mechanic', 'mechanic'], ['mechanic', 'mechanic'], True),
    ],
)
def test_mission_attempt_respects_required_roles(registration, crew, missions, required_roles, assigned_roles, expected_can_start):
    missions.add_mission(name="MissionX", reward=100, required_roles=required_roles)

    # Register members and assign roles as requested
    for idx, role in enumerate(assigned_roles, start=1):
        member = registration.register_member(f"M{idx}", role)
        assign_role_checked(registration=registration, crew=crew, member_id=member.name, role=role, skill=60)

    attempt = attempt_mission_with_current_roles(
        missions=missions,
        registration=registration,
        crew=crew,
        mission_name="MissionX",
    )

    assert attempt.can_start is expected_can_start


@pytest.mark.parametrize(
    "role_variant",
    ["MECHANIC", " mechanic ", "Mechanic"],
)
def test_mission_roles_are_case_insensitive(registration, crew, missions, role_variant):
    missions.add_mission(name="Repair", reward=0, required_roles=["mechanic"])

    member = registration.register_member("Ben", "Mechanic")
    assign_role_checked(registration=registration, crew=crew, member_id=member.name, role=role_variant, skill=70)

    attempt = attempt_mission_with_current_roles(missions=missions, registration=registration, crew=crew, mission_name="Repair")
    assert attempt.can_start is True


def test_mission_missing_roles_reports_duplicates(registration, crew, missions):
    missions.add_mission(name="Big Repair", reward=0, required_roles=["mechanic", "mechanic"])

    member = registration.register_member("Ben", "Mechanic")
    assign_role_checked(registration=registration, crew=crew, member_id=member.name, role="mechanic", skill=70)

    attempt = attempt_mission_with_current_roles(
        missions=missions,
        registration=registration,
        crew=crew,
        mission_name="Big Repair",
    )

    assert attempt.can_start is False
    assert list(attempt.missing_roles) == ["mechanic"]


def test_mission_succeeds_after_registering_and_assigning_missing_role(registration, crew, missions):
    missions.add_mission(name="Tow", reward=50, required_roles=["mechanic"])

    attempt1 = attempt_mission_with_current_roles(missions=missions, registration=registration, crew=crew, mission_name="Tow")
    assert attempt1.can_start is False

    mech = registration.register_member("Ben", "Mechanic")
    assign_role_checked(registration=registration, crew=crew, member_id=mech.name, role="mechanic", skill=75)

    attempt2 = attempt_mission_with_current_roles(missions=missions, registration=registration, crew=crew, mission_name="Tow")
    assert attempt2.can_start is True
