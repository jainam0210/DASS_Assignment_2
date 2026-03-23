from __future__ import annotations

import pytest

from integration.tests.integration_helpers import add_basic_car, purchase_upgrade_and_apply


@pytest.mark.parametrize("upgrade_name", ["ECU Tune", "Performance Tires", "Turbo Kit", "Lightweight Body"])
def test_upgrade_purchase_deducts_cash_and_updates_stats(garage, inventory, upgrade_name):
    add_basic_car(inventory, "Car-01")

    # Ensure enough cash for any default upgrade
    inventory.add_cash(10_000)
    before_cash = inventory.cash_balance
    before_stats = inventory.get_car("Car-01")["stats"].copy()

    boost = purchase_upgrade_and_apply(garage=garage, inventory=inventory, car_id="Car-01", upgrade_name=upgrade_name)

    after_cash = inventory.cash_balance
    after_stats = inventory.get_car("Car-01")["stats"]

    # Cash must decrease by upgrade cost
    cost = garage.catalog[upgrade_name].cost
    assert after_cash == before_cash - cost

    # Car stats must reflect boost payload
    for stat, delta in boost.items():
        assert after_stats[stat] == before_stats.get(stat, 0) + delta


@pytest.mark.parametrize("upgrade_name", ["ECU Tune", "Performance Tires", "Turbo Kit", "Lightweight Body"])
def test_upgrade_purchase_rejected_if_insufficient_cash_and_no_state_change(garage, inventory, upgrade_name):
    add_basic_car(inventory, "Car-01")

    # Set cash to just below required cost
    cost = garage.catalog[upgrade_name].cost
    if cost == 0:
        pytest.skip("No zero-cost upgrades in default catalog")

    inventory.add_cash(cost - 1)
    before_cash = inventory.cash_balance
    before_car = inventory.get_car("Car-01")

    with pytest.raises(Exception):
        purchase_upgrade_and_apply(garage=garage, inventory=inventory, car_id="Car-01", upgrade_name=upgrade_name)

    assert inventory.cash_balance == before_cash
    assert inventory.get_car("Car-01") == before_car


def test_multiple_upgrades_stack_stat_boosts(garage, inventory):
    add_basic_car(inventory, "Car-01", stats={"speed": 100, "handling": 80, "acceleration": 50})
    inventory.add_cash(10_000)

    before = inventory.get_car("Car-01")["stats"].copy()

    purchase_upgrade_and_apply(garage=garage, inventory=inventory, car_id="Car-01", upgrade_name="ECU Tune")
    purchase_upgrade_and_apply(garage=garage, inventory=inventory, car_id="Car-01", upgrade_name="Turbo Kit")

    after = inventory.get_car("Car-01")["stats"]
    assert after["speed"] == before["speed"] + garage.catalog["ECU Tune"].stat_boost["speed"] + garage.catalog["Turbo Kit"].stat_boost["speed"]


def test_upgrade_deducts_exact_cost_from_inventory(garage, inventory):
    add_basic_car(inventory, "Car-01")
    inventory.add_cash(1000)

    cost = garage.catalog["ECU Tune"].cost
    before = inventory.cash_balance

    purchase_upgrade_and_apply(garage=garage, inventory=inventory, car_id="Car-01", upgrade_name="ECU Tune")
    assert inventory.cash_balance == before - cost
