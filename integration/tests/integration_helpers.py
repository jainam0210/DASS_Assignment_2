"""Integration-layer helpers for scenario tests.

Standalone modules intentionally don't cross-import each other.
These helpers model the *integration rules* that connect them.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Sequence

from integration.code.crew_management import CrewManager
from integration.code.garage_upgrades import GarageSystem
from integration.code.inventory import InventorySystem
from integration.code.mission_planning import MissionPlanner
from integration.code.race_management import RaceManager
from integration.code.registration import RegistrationSystem
from integration.code.results import ResultsSystem
from integration.code.sponsorships import SponsorshipManager


def normalize_role(role: str) -> str:
    return (role or "").strip().lower()


def registered_ids(registration: RegistrationSystem) -> set[str]:
    return {m.name for m in registration.members}


def assign_role_checked(
    *,
    registration: RegistrationSystem,
    crew: CrewManager,
    member_id: str,
    role: str,
    skill: int,
) -> None:
    if member_id not in registered_ids(registration):
        raise ValueError("Member must be registered before role assignment")
    crew.assign_role_and_skill(member_id, role, skill)


def available_roles(registration: RegistrationSystem, crew: CrewManager) -> List[str]:
    roles: List[str] = []
    for member_id in registered_ids(registration):
        if crew.is_assigned(member_id):
            roles.append(crew.get_role_and_skill(member_id).role)
    return roles


def enter_race_checked(
    *,
    registration: RegistrationSystem,
    crew: CrewManager,
    races: RaceManager,
    race_name: str,
    member_id: str,
    car_id: str,
) -> None:
    if member_id not in registered_ids(registration):
        raise ValueError("Member must be registered before entering a race")

    assignment = crew.get_role_and_skill(member_id)
    if normalize_role(assignment.role) != "driver":
        raise PermissionError("Only crew members with role 'driver' can enter races")

    races.enter_race(race_name, member_id, car_id)


def record_win_and_apply_prize(
    *,
    results: ResultsSystem,
    inventory: InventorySystem,
    race_id: str,
    winner_id: str,
    prize_money: int,
) -> None:
    results.record_result(race_id=race_id, winner_id=winner_id, prize_money=prize_money)
    if prize_money > 0:
        inventory.add_cash(prize_money)


def attempt_mission_with_current_roles(
    *,
    missions: MissionPlanner,
    registration: RegistrationSystem,
    crew: CrewManager,
    mission_name: str,
):
    return missions.attempt_mission(mission_name, available_roles(registration, crew))


def record_sponsor_win_and_apply_payout(
    *,
    sponsors: SponsorshipManager,
    inventory: InventorySystem,
) -> int:
    payout = sponsors.record_win()
    if payout > 0:
        inventory.add_cash(payout)
    return payout


def add_basic_car(
    inventory: InventorySystem,
    car_id: str,
    *,
    make: str = "StreetWorks",
    model: str = "Vortex",
    stats: Mapping[str, int] | None = None,
) -> None:
    if stats is None:
        stats = {"speed": 100, "handling": 80}
    inventory.add_car(
        car_id,
        {
            "make": make,
            "model": model,
            "stats": dict(stats),
            "status": "ok",
        },
        overwrite=True,
    )


def purchase_upgrade_and_apply(
    *,
    garage: GarageSystem,
    inventory: InventorySystem,
    car_id: str,
    upgrade_name: str,
) -> Dict[str, int]:
    car_details = inventory.get_car(car_id)

    current_cash_int = int(inventory.cash_balance)
    purchase = garage.purchase_upgrade(car_id=car_id, upgrade_name=upgrade_name, current_cash=current_cash_int)
    cost = current_cash_int - purchase.remaining_cash

    if cost > 0:
        inventory.deduct_cash(cost)

    car_details.setdefault("stats", {})
    for stat, delta in purchase.stat_boost.items():
        car_details["stats"][stat] = int(car_details["stats"].get(stat, 0)) + int(delta)

    inventory.add_car(car_id, car_details, overwrite=True)
    return dict(purchase.stat_boost)
