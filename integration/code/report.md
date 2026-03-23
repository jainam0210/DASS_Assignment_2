## Module 1: Registration (registration.py)

The Registration module provides a minimal, in-memory way to register crew members for Street Race Manager.

**Purpose**
- Capture a crew member’s identity (name) and role.
- Validate inputs and prevent duplicate registrations.

**Key Classes**
- `CrewMember`: Data class representing a single registered member.
- `RegistrationSystem`: In-memory registry with `register_member(name, role)` for input validation, duplicate checks, and storing registrations.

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

**Notes / Constraints**
- Independent by design: does not import or validate against Race Management or Inventory.
- Stores race/driver identifiers as raw IDs (strings/ints) for later wiring.
