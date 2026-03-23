from __future__ import annotations

import pytest

from integration.tests.integration_helpers import (
    add_basic_car,
    assign_role_checked,
    enter_race_checked,
    purchase_upgrade_and_apply,
    record_sponsor_win_and_apply_payout,
    record_win_and_apply_prize,
)


@pytest.mark.parametrize(
    "damage_happens, sponsor_target",
    [
        (False, 1),
        (True, 1),
        (True, 2),
        (False, 2),
    ],
)
def test_end_to_end_race_sponsor_optional_damage_and_repair(
    registration,
    crew,
    inventory,
    races,
    results,
    missions,
    sponsors,
    garage,
    damage_happens,
    sponsor_target,
):
    # Registration + crew roles
    driver = registration.register_member("Aisha", "Driver")
    mech = registration.register_member("Ben", "Mechanic")
    assign_role_checked(registration=registration, crew=crew, member_id=driver.name, role="driver", skill=80)
    assign_role_checked(registration=registration, crew=crew, member_id=mech.name, role="mechanic", skill=70)

    # Inventory car
    add_basic_car(inventory, "Car-01")

    # Sponsorship
    sponsors.add_sponsor(name="NitroCorp", target_wins=sponsor_target, bonus_payout=300)
    sponsors.sign_sponsor("NitroCorp")

    # Race setup + entry
    races.create_race("Dockyard Dash", difficulty=2, prize=500)
    enter_race_checked(
        registration=registration,
        crew=crew,
        races=races,
        race_name="Dockyard Dash",
        member_id=driver.name,
        car_id="Car-01",
    )

    start_cash = inventory.cash_balance

    # Win race -> Results + Inventory cash
    record_win_and_apply_prize(
        results=results,
        inventory=inventory,
        race_id="Dockyard Dash",
        winner_id=driver.name,
        prize_money=races.get_race("Dockyard Dash").prize_money,
    )

    # Sponsor win progress -> optional payout -> Inventory cash
    payout = record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
    assert payout in {0, 300}

    expected_cash = start_cash + 500 + payout
    assert inventory.cash_balance == expected_cash

    # Optional damage + repair mission gating
    if damage_happens:
        car = inventory.get_car("Car-01")
        car["status"] = "damaged"
        inventory.add_car("Car-01", car, overwrite=True)

        missions.add_mission(name="Quick Repair", reward=0, required_roles=["mechanic"])
        attempt = missions.attempt_mission("Quick Repair", [crew.get_role_and_skill(mech.name).role])
        assert attempt.can_start is True

        car2 = inventory.get_car("Car-01")
        car2["status"] = "ok"
        inventory.add_car("Car-01", car2, overwrite=True)

    assert inventory.get_car("Car-01").get("status") in {"ok", "damaged"}

    # Upgrade purchase after earning money
    inventory.add_cash(1000)
    before_stats = inventory.get_car("Car-01")["stats"].copy()
    purchase_upgrade_and_apply(garage=garage, inventory=inventory, car_id="Car-01", upgrade_name="ECU Tune")
    after_stats = inventory.get_car("Car-01")["stats"]
    assert after_stats["speed"] == before_stats.get("speed", 0) + garage.catalog["ECU Tune"].stat_boost["speed"]


def test_end_to_end_repair_rejected_without_mechanic(registration, crew, inventory, missions):
    # Driver only; no mechanic
    driver = registration.register_member("Aisha", "Driver")
    assign_role_checked(registration=registration, crew=crew, member_id=driver.name, role="driver", skill=80)

    add_basic_car(inventory, "Car-01")
    car = inventory.get_car("Car-01")
    car["status"] = "damaged"
    inventory.add_car("Car-01", car, overwrite=True)

    missions.add_mission(name="Quick Repair", reward=0, required_roles=["mechanic"])

    attempt = missions.attempt_mission("Quick Repair", [crew.get_role_and_skill(driver.name).role])
    assert attempt.can_start is False
    assert "mechanic" in attempt.missing_roles
