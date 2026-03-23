"""Street Race Manager — Interactive CLI Integration.

This script wires together all standalone modules into an interactive
command-line system driven by user input.

Run:
    python integration/code/main.py
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from crew_management import CrewManager
from garage_upgrades import GarageSystem, InsufficientCashError
from inventory import InventorySystem
from mission_planning import MissionPlanner
from race_management import RaceManager
from registration import RegistrationSystem
from results import ResultsSystem
from sponsorships import NoActiveSponsorError, SponsorshipManager


def _normalize_role(role: str) -> str:
    return (role or "").strip().lower()


def _ask_str(prompt: str) -> str:
    return input(prompt).strip()


def _ask_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Invalid number. Please enter an integer.")


def _ask_yes_no(prompt: str) -> bool:
    while True:
        raw = input(f"{prompt} (y/n): ").strip().lower()
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False
        print("Please enter 'y' or 'n'.")


def _get_registered_ids(registration: RegistrationSystem) -> Sequence[str]:
    return [m.name for m in registration.members]


def _available_roles(crew: CrewManager, registered_ids: Sequence[str]) -> List[str]:
    roles: List[str] = []
    for member_id in registered_ids:
        if crew.is_assigned(member_id):
            roles.append(crew.get_role_and_skill(member_id).role)
    return roles


def _has_role(crew: CrewManager, registered_ids: Sequence[str], required_role: str) -> bool:
    required = _normalize_role(required_role)
    for member_id in registered_ids:
        if not crew.is_assigned(member_id):
            continue
        if _normalize_role(crew.get_role_and_skill(member_id).role) == required:
            return True
    return False


def main() -> None:
    registration = RegistrationSystem()
    crew = CrewManager()
    inventory = InventorySystem(starting_cash=0)
    races = RaceManager()
    results = ResultsSystem()
    missions = MissionPlanner()
    sponsors = SponsorshipManager()
    garage = GarageSystem()

    damaged_cars: Dict[str, bool] = {}

    while True:
        print("\n=== Street Race Manager ===")
        print("1. Register Crew Member")
        print("2. Assign Role & Skill")
        print("3. Manage Inventory")
        print("4. Run a Race")
        print("5. Plan Mission")
        print("6. Garage Upgrades")
        print("7. Sponsorships")
        print("8. Exit")

        choice = _ask_str("Select an option: ")

        # ----------------------------
        # 1) Registration
        # ----------------------------
        if choice == "1":
            try:
                name = _ask_str("Crew member name: ")
                role = _ask_str("Crew member role (for registration record): ")
                member = registration.register_member(name, role)
                print(f"Registered: {member.name} ({member.role})")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # 2) Crew role assignment (requires registration)
        # ----------------------------
        elif choice == "2":
            try:
                member_id = _ask_str("Member ID (name): ")
                if member_id not in set(_get_registered_ids(registration)):
                    print("Error: Member must be registered before role assignment.")
                    continue

                role = _ask_str("Assign role (e.g., driver, mechanic): ")
                skill = _ask_int("Assign skill level (1-100): ")
                assignment = crew.assign_role_and_skill(member_id, role, skill)
                print(f"Assigned: {member_id} -> {assignment.role} (skill {assignment.skill_level})")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # 3) Inventory
        # ----------------------------
        elif choice == "3":
            print("\n--- Inventory ---")
            print("1. Add Car")
            print("2. List Cars")
            print("3. Add Cash")
            print("4. Deduct Cash")
            print("5. Add Spare Part")
            print("6. Remove Spare Part")
            print("7. Add Tool")
            print("8. Remove Tool")
            print("9. Snapshot")
            sub = _ask_str("Select an option: ")

            try:
                if sub == "1":
                    car_id = _ask_str("Car ID/name: ")
                    make = _ask_str("Make (optional): ")
                    model = _ask_str("Model (optional): ")
                    speed = _ask_int("Base speed (int): ")
                    handling = _ask_int("Base handling (int): ")
                    details = {
                        "make": make,
                        "model": model,
                        "stats": {"speed": speed, "handling": handling},
                        "status": "ok",
                    }
                    inventory.add_car(car_id, details, overwrite=True)
                    damaged_cars[car_id] = False
                    print("Car added/updated.")

                elif sub == "2":
                    cars = inventory.list_cars()
                    if not cars:
                        print("No cars in inventory.")
                    else:
                        for cid, details in cars.items():
                            print(f"- {cid}: {details}")

                elif sub == "3":
                    amount = _ask_int("Amount to add: ")
                    inventory.add_cash(amount)
                    print(f"Cash balance: {inventory.cash_balance:.2f}")

                elif sub == "4":
                    amount = _ask_int("Amount to deduct: ")
                    inventory.deduct_cash(amount)
                    print(f"Cash balance: {inventory.cash_balance:.2f}")

                elif sub == "5":
                    name = _ask_str("Spare part name: ")
                    qty = _ask_int("Quantity to add: ")
                    new_qty = inventory.add_spare_part(name, qty)
                    print(f"{name}: {new_qty}")

                elif sub == "6":
                    name = _ask_str("Spare part name: ")
                    qty = _ask_int("Quantity to remove: ")
                    remaining = inventory.remove_spare_part(name, qty)
                    print(f"{name}: {remaining}")

                elif sub == "7":
                    name = _ask_str("Tool name: ")
                    qty = _ask_int("Quantity to add: ")
                    new_qty = inventory.add_tool(name, qty)
                    print(f"{name}: {new_qty}")

                elif sub == "8":
                    name = _ask_str("Tool name: ")
                    qty = _ask_int("Quantity to remove: ")
                    remaining = inventory.remove_tool(name, qty)
                    print(f"{name}: {remaining}")

                elif sub == "9":
                    snap = inventory.snapshot()
                    print(f"Cash: {snap.cash_balance:.2f}")
                    print(f"Cars: {snap.cars}")
                    print(f"Spare parts: {snap.spare_parts}")
                    print(f"Tools: {snap.tools}")
                else:
                    print("Invalid inventory option.")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # 4) Race Management + Results + Inventory cash update + Damage simulation
        # ----------------------------
        elif choice == "4":
            print("\n--- Race ---")
            print("1. Create Race")
            print("2. List Races")
            print("3. Enter Race")
            print("4. Run Race (record result + cash update + optional damage)")
            sub = _ask_str("Select an option: ")

            try:
                if sub == "1":
                    name = _ask_str("Race name: ")
                    difficulty = _ask_int("Difficulty level (positive int): ")
                    prize = _ask_int("Prize money (non-negative int): ")
                    races.create_race(name, difficulty, prize)
                    print("Race created.")

                elif sub == "2":
                    all_races = races.list_races()
                    if not all_races:
                        print("No races created.")
                    else:
                        for r in all_races:
                            print(f"- {r.name}: difficulty={r.difficulty_level}, prize={r.prize_money}")

                elif sub == "3":
                    race_name = _ask_str("Race name: ")
                    driver_id = _ask_str("Driver ID (name): ")
                    car_id = _ask_str("Car ID/name: ")

                    assignment = crew.get_role_and_skill(driver_id)
                    if _normalize_role(assignment.role) != "driver":
                        print("Error: Only crew members with role 'driver' can enter races.")
                        continue

                    inventory.get_car(car_id)  # ensures car exists
                    races.enter_race(race_name, driver_id, car_id)
                    print("Entry recorded.")

                elif sub == "4":
                    race_name = _ask_str("Race name: ")
                    driver_id = _ask_str("Driver ID (name): ")
                    car_id = _ask_str("Car ID/name: ")

                    assignment = crew.get_role_and_skill(driver_id)
                    if _normalize_role(assignment.role) != "driver":
                        print("Error: Only crew members with role 'driver' can enter races.")
                        continue

                    inventory.get_car(car_id)
                    races.enter_race(race_name, driver_id, car_id)

                    did_win = _ask_yes_no("Did this driver win the race?")
                    if not did_win:
                        print("Result not recorded (no winner selected).")
                        continue

                    prize_money = races.get_race(race_name).prize_money
                    results.record_result(race_id=race_name, winner_id=driver_id, prize_money=prize_money)

                    # Business rule: prize money must update inventory cash
                    inventory.add_cash(prize_money)
                    print(f"Prize awarded. Cash balance: {inventory.cash_balance:.2f}")

                    # Sponsorship payout (if active) must be added to Inventory
                    try:
                        payout = sponsors.record_win()
                    except NoActiveSponsorError:
                        payout = 0

                    if payout:
                        inventory.add_cash(payout)
                        print(f"Sponsor payout received: {payout}. Cash balance: {inventory.cash_balance:.2f}")

                    # Damage simulation and rule 7 support
                    damaged = _ask_yes_no("Was the car damaged during the race?")
                    if damaged:
                        car_details = inventory.get_car(car_id)
                        car_details["status"] = "damaged"
                        inventory.add_car(car_id, car_details, overwrite=True)
                        damaged_cars[car_id] = True
                        print("Car marked as damaged.")
                    else:
                        damaged_cars[car_id] = False
                        print("Car status unchanged.")
                else:
                    print("Invalid race option.")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # 5) Mission Planning (role availability enforcement + repair gating)
        # ----------------------------
        elif choice == "5":
            print("\n--- Mission Planning ---")
            print("1. Add Mission")
            print("2. List Missions")
            print("3. Attempt Mission")
            print("4. Repair Damaged Car (requires mechanic)")
            sub = _ask_str("Select an option: ")

            try:
                registered_ids = _get_registered_ids(registration)

                if sub == "1":
                    name = _ask_str("Mission name: ")
                    reward = _ask_int("Reward (non-negative int): ")
                    roles_raw = _ask_str("Required roles (comma-separated, e.g., driver,mechanic): ")
                    required_roles = [r.strip() for r in roles_raw.split(",") if r.strip()]
                    missions.add_mission(name=name, reward=reward, required_roles=required_roles)
                    print("Mission added.")

                elif sub == "2":
                    all_missions = missions.list_missions()
                    if not all_missions:
                        print("No missions available.")
                    else:
                        for m in all_missions:
                            print(f"- {m.name}: reward={m.reward}, required_roles={list(m.required_roles)}")

                elif sub == "3":
                    mission_name = _ask_str("Mission name: ")
                    roles = _available_roles(crew, registered_ids)
                    attempt = missions.attempt_mission(mission_name, roles)
                    if attempt.can_start:
                        print("Mission can start.")
                    else:
                        print(f"Mission cannot start. Missing roles: {list(attempt.missing_roles)}")

                elif sub == "4":
                    car_id = _ask_str("Car ID/name to repair: ")
                    car_details = inventory.get_car(car_id)
                    is_damaged = car_details.get("status") == "damaged" or damaged_cars.get(car_id, False)

                    if not is_damaged:
                        print("This car is not marked as damaged.")
                        continue

                    # Rule 7: explicit check for mechanic availability before repair
                    if not _has_role(crew, registered_ids, "mechanic"):
                        print("Error: Cannot repair. No mechanic role available in crew.")
                        continue

                    # Also validate via mission-planning logic
                    try:
                        missions.get_mission("Quick Repair")
                    except Exception:
                        missions.add_mission(name="Quick Repair", reward=0, required_roles=["mechanic"])

                    roles = _available_roles(crew, registered_ids)
                    attempt = missions.attempt_mission("Quick Repair", roles)
                    if not attempt.can_start:
                        print(f"Repair mission cannot start. Missing roles: {list(attempt.missing_roles)}")
                        continue

                    car_details["status"] = "ok"
                    inventory.add_car(car_id, car_details, overwrite=True)
                    damaged_cars[car_id] = False
                    print("Repair completed. Car status set to 'ok'.")

                else:
                    print("Invalid mission option.")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # 6) Garage Upgrades (must deduct cash + apply stat boost)
        # ----------------------------
        elif choice == "6":
            print("\n--- Garage Upgrades ---")
            print("1. View Catalog")
            print("2. Purchase Upgrade")
            sub = _ask_str("Select an option: ")

            try:
                if sub == "1":
                    catalog = garage.catalog
                    for name, upgrade in catalog.items():
                        print(f"- {name}: cost={upgrade.cost}, boost={upgrade.stat_boost}")

                elif sub == "2":
                    car_id = _ask_str("Car ID/name: ")
                    upgrade_name = _ask_str("Upgrade name: ")

                    car_details = inventory.get_car(car_id)

                    current_cash_int = int(inventory.cash_balance)
                    purchase = garage.purchase_upgrade(
                        car_id=car_id,
                        upgrade_name=upgrade_name,
                        current_cash=current_cash_int,
                    )

                    cost = current_cash_int - purchase.remaining_cash
                    if cost < 0:
                        raise RuntimeError("Computed negative upgrade cost")

                    # Business rule: upgrades must successfully deduct cash
                    inventory.deduct_cash(cost)

                    # Apply the stat boost to the car
                    car_details.setdefault("stats", {})
                    for stat, delta in purchase.stat_boost.items():
                        car_details["stats"][stat] = int(car_details["stats"].get(stat, 0)) + int(delta)

                    inventory.add_car(car_id, car_details, overwrite=True)
                    print(f"Upgrade purchased. Cash balance: {inventory.cash_balance:.2f}")
                    print(f"Updated car stats: {inventory.get_car(car_id).get('stats')}")
                else:
                    print("Invalid garage option.")
            except InsufficientCashError as exc:
                print(f"Error: {exc}")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # 7) Sponsorships (payout must be added to Inventory)
        # ----------------------------
        elif choice == "7":
            print("\n--- Sponsorships ---")
            print("1. Add Sponsor")
            print("2. Sign Sponsor")
            print("3. Record Win (apply payout to cash if fulfilled)")
            print("4. View Active Sponsor")
            sub = _ask_str("Select an option: ")

            try:
                if sub == "1":
                    name = _ask_str("Sponsor name: ")
                    target = _ask_int("Target wins (positive int): ")
                    payout = _ask_int("Bonus payout (non-negative int): ")
                    sponsors.add_sponsor(name=name, target_wins=target, bonus_payout=payout)
                    print("Sponsor added.")

                elif sub == "2":
                    name = _ask_str("Sponsor name to sign: ")
                    sponsors.sign_sponsor(name)
                    print("Sponsor contract activated. Win progress reset.")

                elif sub == "3":
                    payout = sponsors.record_win()
                    if payout:
                        inventory.add_cash(payout)
                        print(f"Contract fulfilled! Payout={payout}. Cash balance: {inventory.cash_balance:.2f}")
                    else:
                        print("Win recorded. No payout yet.")

                elif sub == "4":
                    active = sponsors.active_sponsor
                    if active is None:
                        print("No active sponsor contract.")
                    else:
                        print(f"Active sponsor: {active.name} (target_wins={active.target_wins}, payout={active.bonus_payout})")
                        print(f"Win progress: {sponsors.wins_progress}")
                else:
                    print("Invalid sponsorship option.")
            except Exception as exc:
                print(f"Error: {exc}")

        # ----------------------------
        # Exit
        # ----------------------------
        elif choice == "8":
            print("Goodbye.")
            return

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
