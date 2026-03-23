## Module 1: Registration (registration.py)

The Registration module registers new crew members and stores their name and role in an in-memory registry. It defines a `CrewMember` data class to represent each member, and a `RegistrationSystem` class that provides `register_member(name, role)` to validate inputs, prevent duplicate names, and persist registrations.

## Module 2: Crew Management (crew_management.py)

The Crew Management module tracks role assignments and skill levels for crew members using an in-memory mapping keyed by member ID (name or identifier). It provides a `CrewManager` class to assign/update a member’s role and validated skill level (1–100) and retrieve the stored role/skill information.

## Module 3: Inventory (inventory.py)

The Inventory module maintains the system’s in-memory state for assets and funds. It defines an `InventorySystem` class that tracks cars (by name with optional detail dictionaries), spare parts and tools (by name with integer quantities), and a numeric cash balance. The module provides basic add/remove operations for cars, parts, and tools, along with methods to add/deduct cash and capture a snapshot of the current inventory state.
