"""Street Race Manager — Integration Script.

This script integrates the standalone modules into a single simulated workflow.
It demonstrates and enforces the required business rules without adding new
module dependencies between the standalone components.

Run:
    python integration/code/main.py
"""

from __future__ import annotations

from dataclasses import asdict

from crew_management import CrewManager
from garage_upgrades import GarageSystem, InsufficientCashError
from inventory import InventorySystem
from mission_planning import MissionPlanner
from race_management import RaceManager
from registration import RegistrationSystem
from results import ResultsSystem
from sponsorships import SponsorshipManager


def _normalize_role(role: str) -> str:
    return (role or "").strip().lower()


def demo_workflow() -> None:
    """Run a complete, valid scenario using all 8 modules.

    Enforced rules:
    - Registration is required before role assignment.
    - Only crew with role 'driver' can be entered into a race.
    - Recording a race result increases Inventory cash (prize money).
    - Missions cannot start unless required roles are available.
    - Sponsorship payouts are added to Inventory.
    - Garage upgrades deduct Inventory cash and apply stats to a car.
    - If a car is damaged during a race, a mechanic must be available before
      a repair mission can proceed.
    """

    # Initialize all systems
    registration = RegistrationSystem()
    crew = CrewManager()
    inventory = InventorySystem(starting_cash=1_000)
    races = RaceManager()
    results = ResultsSystem()
    missions = MissionPlanner()
    sponsors = SponsorshipManager()
    garage = GarageSystem()

    # ----------------------------
    # 1) Registration -> Role assignment gating
    # ----------------------------
    driver_member = registration.register_member("Aisha", "Driver")
    mechanic_member = registration.register_member("Ben", "Mechanic")

    registered_ids = {m.name for m in registration.members}

    def assign_role(member_id: str, role: str, skill_level: int) -> None:
        if member_id not in registered_ids:
            raise ValueError("Member must be registered before role assignment")
        crew.assign_role_and_skill(member_id, role, skill_level)

    assign_role(driver_member.name, "driver", 85)
    assign_role(mechanic_member.name, "mechanic", 78)

    # ----------------------------
    # 2) Inventory setup: add car + apply later upgrades
    # ----------------------------
    car_id = "Car-01"
    inventory.add_car(car_id, {"make": "StreetWorks", "model": "Vortex", "stats": {"speed": 100, "handling": 80}})

    # ----------------------------
    # 3) Sponsorship: sign and track wins; payout must go to Inventory
    # ----------------------------
    sponsors.add_sponsor(name="NitroCorp", target_wins=1, bonus_payout=300)
    sponsors.sign_sponsor("NitroCorp")

    # ----------------------------
    # 4) Race creation and entry rules
    #    Only 'driver' role may enter.
    # ----------------------------
    races.create_race(name="Dockyard Dash", difficulty=2, prize=500)

    def enter_race_if_driver(race_name: str, driver_id: str, car_id_: str) -> None:
        assignment = crew.get_role_and_skill(driver_id)
        if _normalize_role(assignment.role) != "driver":
            raise PermissionError("Only crew members with role 'driver' can enter races")
        races.enter_race(race_name, driver_id, car_id_)

    enter_race_if_driver("Dockyard Dash", driver_member.name, car_id)

    # ----------------------------
    # 5) Simulate race outcome: car gets damaged, record result,
    #    and update Inventory cash with prize money.
    # ----------------------------
    car_details = inventory.get_car(car_id)
    car_details.setdefault("status", "ok")
    car_details["status"] = "damaged"
    inventory.add_car(car_id, car_details, overwrite=True)

    race_id = "Dockyard Dash"  # use name as identifier in integration
    winner_id = driver_member.name
    prize_money = races.get_race("Dockyard Dash").prize_money

    results.record_result(race_id=race_id, winner_id=winner_id, prize_money=prize_money)
    inventory.add_cash(prize_money)

    # Sponsorship win progress + payout -> Inventory
    payout = sponsors.record_win()
    if payout:
        inventory.add_cash(payout)

    # ----------------------------
    # 6) Missions: must have required roles available.
    #    If the car is damaged, a repair mission requires a mechanic.
    # ----------------------------
    missions.add_mission(name="Quick Repair", reward=150, required_roles=["mechanic"])

    if inventory.get_car(car_id).get("status") == "damaged":
        available_roles = [
            crew.get_role_and_skill(member_id).role
            for member_id in registered_ids
            if crew.is_assigned(member_id)
        ]
        attempt = missions.attempt_mission("Quick Repair", available_roles)
        if not attempt.can_start:
            raise RuntimeError(f"Repair mission cannot start, missing roles: {attempt.missing_roles}")

        # Repair proceeds (simulate status update)
        repaired_car = inventory.get_car(car_id)
        repaired_car["status"] = "ok"
        inventory.add_car(car_id, repaired_car, overwrite=True)

    # ----------------------------
    # 7) Garage upgrades: must deduct cash and apply stats
    # ----------------------------
    upgrade_to_buy = "ECU Tune"

    current_cash_int = int(inventory.cash_balance)
    try:
        purchase = garage.purchase_upgrade(car_id=car_id, upgrade_name=upgrade_to_buy, current_cash=current_cash_int)
    except InsufficientCashError as exc:
        raise RuntimeError("Upgrade purchase failed unexpectedly in demo workflow") from exc

    # Deduct cash from Inventory (integration is responsible for applying the change)
    cost = current_cash_int - purchase.remaining_cash
    if cost < 0:
        raise RuntimeError("Computed negative upgrade cost; integration logic error")
    inventory.deduct_cash(cost)

    # Apply stat boosts to the car
    boosted = inventory.get_car(car_id)
    boosted.setdefault("stats", {})
    for stat, delta in purchase.stat_boost.items():
        boosted["stats"][stat] = int(boosted["stats"].get(stat, 0)) + int(delta)
    inventory.add_car(car_id, boosted, overwrite=True)

    # ----------------------------
    # Final state output (kept minimal; can be extended during integration)
    # ----------------------------
    snapshot = inventory.snapshot()
    print("=== Demo Workflow Complete ===")
    print(f"Cash balance: {snapshot.cash_balance:.2f}")
    print(f"Cars: {snapshot.cars}")
    print(f"Race results: {[asdict(r) for r in results.history()]}")
    print(f"Rankings: {[asdict(r) for r in results.list_rankings(sort_by='wins')]} ")


def main() -> None:
    demo_workflow()


if __name__ == "__main__":
    main()
