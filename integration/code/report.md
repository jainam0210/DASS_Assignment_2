## Module 1: Registration (registration.py)

The Registration module provides a minimal, in-memory way to register crew members for Street Race Manager.

**Purpose**
- Capture a crew member’s identity (name) and role.
- Validate inputs and prevent duplicate registrations.

**Key Classes**
- `CrewMember`: Data class representing a single registered member.
- `RegistrationSystem`: In-memory registry with `register_member(name, role)` for input validation, duplicate checks, and storing registrations.

**Key Methods**
- `RegistrationSystem.register_member(name, role)`: Registers a new crew member (with validation).
- `RegistrationSystem.members`: Returns the list of registered members.

**Notes / Constraints**
- Stores data in memory only (no file/database persistence).
- Designed to be independent so it can be integrated later.

## Module 2: Crew Management (crew_management.py)

The Crew Management module manages crew attributes after registration (role assignments and skill levels) using in-memory data structures.

**Purpose**
- Track and update each crew member’s role and skill level.
- Provide a single interface for role/skill edits and lookups.

**Key Classes**
- `CrewManager`: Maintains an internal mapping keyed by member identifier. Supports setting/updating role and a validated skill level (1–100), and retrieving stored member details.

**Key Methods**
- `CrewManager.assign_role_and_skill(member_id, role, skill_level)`: Creates/updates a member’s role assignment.
- `CrewManager.get_role_and_skill(member_id)`: Retrieves the stored assignment (raises if missing).
- `CrewManager.try_get_role_and_skill(member_id)`: Retrieves the stored assignment (returns `None` if missing).
- `CrewManager.is_assigned(member_id)`: Checks if a member has an assignment.

**Notes / Constraints**
- Uses in-memory state only.
- Does not depend on other modules at this stage; integration will connect member IDs to registrations later.

## Module 3: Inventory (inventory.py)

The Inventory module tracks the system’s in-memory assets and funds.

**Purpose**
- Maintain a current view of cars, spare parts, tools, and cash balance.
- Provide basic add/remove operations and safe updates to cash and quantities.

**Key Classes**
- `InventorySystem`: Core in-memory store that tracks:

  - Cars (by name, with optional detail dictionaries)
  - Spare parts (by name with integer quantities)
  - Tools (by name with integer quantities)
  - Cash balance (numeric)
- `InventorySnapshot`: Immutable snapshot structure for capturing current inventory state.

**Key Methods**
- Cars: `add_car(...)`, `remove_car(...)`, `get_car(...)`, `list_cars()`
- Parts/Tools: `add_spare_part(...)` / `remove_spare_part(...)`, `add_tool(...)` / `remove_tool(...)`
- Cash: `add_cash(amount)`, `deduct_cash(amount)`, `cash_balance`
- Snapshot: `snapshot()`

**Notes / Constraints**
- Uses in-memory state only.
- Designed to stay independent of other modules until integration.

## Module 4: Race Management (race_management.py)

The Race Management module defines races and records race entries (which driver and which car entered) without depending on other systems.

**Purpose**
- Define race configurations (difficulty and prize).
- Record race entries using only identifiers (driver_id, car_id) to be resolved during integration.

**Key Classes**
- `Race`: Data class describing a race (name, difficulty level, prize money).
- `RaceEntry`: Data class representing a single entry into a race (race_name, driver_id, car_id).
- `RaceManager`: Manages an in-memory registry of races and a per-race list of entries. Provides `create_race(name, difficulty, prize)` and `enter_race(race_name, driver_id, car_id)`.

**Key Methods**
- `RaceManager.create_race(name, difficulty, prize)`: Creates and stores a race definition.
- `RaceManager.enter_race(race_name, driver_id, car_id)`: Records an entry using raw identifiers.
- `RaceManager.list_races()`: Lists all defined races.
- `RaceManager.list_entries(race_name=None)`: Lists entries for a race or across all races.

**Notes / Constraints**
- Crucially independent: does not import or validate against Inventory/Crew modules.
- Stores driver/car as raw IDs (strings/ints) for later wiring.

## Module 5: Results (results.py)

The Results module records race outcomes and maintains driver rankings in memory.

**Purpose**
- Store a history of race results (who won which race and what prize was awarded).
- Update simple ranking aggregates per driver (e.g., number of wins and total prize money).

**Key Classes**
- `RaceResult`: Data class representing a single outcome (race_id, winner_id, prize_awarded).
- `DriverRanking`: Data class representing per-driver aggregate stats (wins, total prize money).
- `ResultsSystem`: In-memory results store that records outcomes via `record_result(race_id, winner_id, prize_money)` and exposes ranking/history queries.

**Key Methods**
- `ResultsSystem.record_result(race_id, winner_id, prize_money)`: Stores an outcome and updates aggregates.
- `ResultsSystem.history()`: Returns a read-only view of all recorded results.
- `ResultsSystem.get_driver_ranking(driver_id)`: Returns wins and total prize for a driver.
- `ResultsSystem.list_rankings(sort_by=...)`: Lists driver rankings (by wins or total prize).

**Notes / Constraints**
- Independent by design: does not import or validate against Race Management or Inventory.
- Stores race/driver identifiers as raw IDs (strings/ints) for later wiring.

## Module 6: Mission Planning (mission_planning.py)

The Mission Planning module defines missions and checks whether the currently available crew roles satisfy the mission requirements.

**Purpose**
- Define mission configurations (reward and required roles).
- Validate readiness to start a mission by comparing required roles to available roles.

**Key Classes**
- `Mission`: Data class representing a mission (name, reward, required_roles).
- `MissionAttempt`: Data class representing the outcome of attempting a mission (can_start, missing_roles).
- `MissionPlanner`: In-memory mission registry that supports adding/listing missions and `attempt_mission(mission_name, available_crew_roles)`.

**Key Methods**
- `MissionPlanner.add_mission(name, reward, required_roles)`: Defines and stores a mission.
- `MissionPlanner.attempt_mission(mission_name, available_crew_roles)`: Checks if role requirements are satisfied.
- `MissionPlanner.list_missions()`: Lists all available missions.

**Notes / Constraints**
- Independent by design: does not import Crew Management or Inventory.
- Accepts available roles as plain strings to keep modules decoupled until integration.

## Module 7: Sponsorships (sponsorships.py)

The Sponsorships module (Custom Module 1) manages corporate sponsor contracts that award a cash bonus after achieving a target number of race wins.

**Purpose**
- Define sponsor contracts (target wins and bonus payout).
- Track win progress for the currently active contract and return the payout value when fulfilled.

**Key Classes**
- `Sponsor`: Data class representing a sponsorship contract (name, target_wins, bonus_payout).
- `SponsorshipManager`: In-memory sponsor registry and contract tracker.

**Key Methods**
- `SponsorshipManager.add_sponsor(name, target_wins, bonus_payout)`: Adds a sponsor definition.
- `SponsorshipManager.sign_sponsor(sponsor_name)`: Activates a sponsor contract and resets progress.
- `SponsorshipManager.record_win()`: Records a win and returns the payout amount when the target is reached (otherwise 0).

**Notes / Constraints**
- Independent by design: does not import Results or Inventory.
- Returns a payout value only; integration decides how to apply it (e.g., add cash).

## Module 8: Garage Upgrades (garage_upgrades.py)

The Garage Upgrades module (Custom Module 2) provides a catalog of performance upgrades that can be purchased for cars using cash.

**Purpose**
- Define purchasable upgrades (cost and stat boosts).
- Validate upgrade purchases against a provided `current_cash` value and return updated values for integration.

**Key Classes**
- `Upgrade`: Data class representing an upgrade (name, cost, stat_boost).
- `PurchaseResult`: Data class representing a successful purchase result (remaining_cash, stat_boost).
- `GarageSystem`: In-memory upgrade catalog and purchase validator.

**Key Methods**
- `GarageSystem.purchase_upgrade(car_id, upgrade_name, current_cash)`: Checks affordability and returns remaining cash + stat boost payload.
- `GarageSystem.catalog`: Returns a copy of the current upgrade catalog.

**Notes / Constraints**
- Independent by design: does not import Inventory or Crew Management.
- Takes `current_cash` as an argument and returns updated values; integration applies the cash deduction and stat changes.

## Integration: Interactive CLI (main.py)

The Main integration script connects all standalone modules into an interactive, menu-driven command-line system using `input()`.

**Purpose**
- Initialize instances of all system classes and coordinate data flow between modules.
- Provide a `while True` CLI menu that allows a user to perform actions interactively.
- Enforce the required business rules at the integration layer.

**CLI Structure (Top-Level Menu)**
1. Register Crew Member
2. Assign Role & Skill
3. Manage Inventory
4. Run a Race
5. Plan Mission
6. Garage Upgrades
7. Sponsorships
8. Exit

**Business Rules Enforced (Integration Layer)**
- Registration required before role assignment.
- Only crew with assigned role `driver` can enter/run races.
- Recording a winning race result adds the race prize money to Inventory cash.
- Missions can only start if required roles are available (checked via `MissionPlanner.attempt_mission(...)`).
- Sponsorship payouts (when contract target wins are reached) are added to Inventory cash.
- Garage upgrades deduct Inventory cash and apply returned stat boosts to the selected car.
- If a car is marked as damaged, repairing it requires mechanic availability before the repair mission can proceed.

**Notes / Constraints**
- Keeps standalone modules decoupled; integration performs cross-module validation and state updates.
- All data is stored in memory only (no persistence).
