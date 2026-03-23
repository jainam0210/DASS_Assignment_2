from __future__ import annotations

import pytest

from integration.tests.integration_helpers import assign_role_checked, enter_race_checked


@pytest.mark.parametrize("role_variant", ["driver", "Driver", " DRIVER "])
def test_race_entry_succeeds_for_driver_role_variants(registration, crew, races, role_variant):
    member = registration.register_member("Aisha", "Driver")
    assign_role_checked(registration=registration, crew=crew, member_id=member.name, role=role_variant, skill=80)

    races.create_race("Dockyard Dash", difficulty=2, prize=500)
    enter_race_checked(
        registration=registration,
        crew=crew,
        races=races,
        race_name="Dockyard Dash",
        member_id=member.name,
        car_id="Car-01",
    )

    assert len(races.list_entries("Dockyard Dash")) == 1


@pytest.mark.parametrize("member_id", ["X", "NotRegistered", "Ghost"])
def test_race_entry_fails_if_member_not_registered(registration, crew, races, member_id):
    races.create_race("City Circuit", difficulty=1, prize=200)

    with pytest.raises(ValueError):
        enter_race_checked(
            registration=registration,
            crew=crew,
            races=races,
            race_name="City Circuit",
            member_id=member_id,
            car_id="Car-01",
        )


@pytest.mark.parametrize("assigned_role", ["mechanic", "manager"]) 
def test_race_entry_fails_if_registered_but_not_driver(registration, crew, races, assigned_role):
    races.create_race("City Circuit", difficulty=1, prize=200)

    member = registration.register_member("Ben", "Crew")
    assign_role_checked(registration=registration, crew=crew, member_id=member.name, role=assigned_role, skill=50)

    with pytest.raises(PermissionError):
        enter_race_checked(
            registration=registration,
            crew=crew,
            races=races,
            race_name="City Circuit",
            member_id=member.name,
            car_id="Car-02",
        )


def test_race_entry_records_driver_and_car_ids(registration, crew, races):
    member = registration.register_member("Aisha", "Driver")
    assign_role_checked(registration=registration, crew=crew, member_id=member.name, role="driver", skill=80)

    races.create_race("Harbor Sprint", difficulty=2, prize=300)
    enter_race_checked(
        registration=registration,
        crew=crew,
        races=races,
        race_name="Harbor Sprint",
        member_id=member.name,
        car_id="Car-01",
    )

    entry = races.list_entries("Harbor Sprint")[0]
    assert entry.driver_id == member.name
    assert entry.car_id == "Car-01"


def test_duplicate_race_entry_same_driver_and_car_is_rejected(registration, crew, races):
    member = registration.register_member("Aisha", "Driver")
    assign_role_checked(registration=registration, crew=crew, member_id=member.name, role="driver", skill=80)

    races.create_race("Loop", difficulty=1, prize=100)

    enter_race_checked(
        registration=registration,
        crew=crew,
        races=races,
        race_name="Loop",
        member_id=member.name,
        car_id="Car-01",
    )

    with pytest.raises(Exception):
        enter_race_checked(
            registration=registration,
            crew=crew,
            races=races,
            race_name="Loop",
            member_id=member.name,
            car_id="Car-01",
        )


def test_two_drivers_can_enter_same_race_with_different_cars(registration, crew, races):
    a = registration.register_member("Aisha", "Driver")
    b = registration.register_member("Omar", "Driver")
    assign_role_checked(registration=registration, crew=crew, member_id=a.name, role="driver", skill=80)
    assign_role_checked(registration=registration, crew=crew, member_id=b.name, role="driver", skill=60)

    races.create_race("Night Run", difficulty=3, prize=600)
    enter_race_checked(registration=registration, crew=crew, races=races, race_name="Night Run", member_id=a.name, car_id="Car-A")
    enter_race_checked(registration=registration, crew=crew, races=races, race_name="Night Run", member_id=b.name, car_id="Car-B")

    assert len(races.list_entries("Night Run")) == 2


def test_list_entries_across_races_returns_all_entries(registration, crew, races):
    a = registration.register_member("Aisha", "Driver")
    b = registration.register_member("Omar", "Driver")
    assign_role_checked(registration=registration, crew=crew, member_id=a.name, role="driver", skill=80)
    assign_role_checked(registration=registration, crew=crew, member_id=b.name, role="driver", skill=60)

    races.create_race("R1", difficulty=1, prize=100)
    races.create_race("R2", difficulty=1, prize=100)

    enter_race_checked(registration=registration, crew=crew, races=races, race_name="R1", member_id=a.name, car_id="Car-A")
    enter_race_checked(registration=registration, crew=crew, races=races, race_name="R2", member_id=b.name, car_id="Car-B")

    assert len(races.list_entries()) == 2
