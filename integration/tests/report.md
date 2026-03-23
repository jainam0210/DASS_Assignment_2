# Integration Test Report (Street Race Manager)

This document lists and justifies all integration scenario tests under `integration/tests/`.

## Number of Test Cases

- Total executed test cases (pytest count): **74**
- Test type for this suite: **Integration / Scenario tests** (multi-module interactions; not unit tests)

Notes on counting:
- Parametrized tests expand into multiple executed test cases.
- This report documents each test function, and indicates how many executed cases it expands to.

## Test Case Catalog

Legend:
- **Test Case**: pytest test function name
- **Cases**: number of executed cases (parametrization expansion)
- **Type**: integration/scenario (multi-module)

### File: integration/tests/test_integration.py

1) Test case: `test_01_register_assign_driver_and_enter_race_success`
- Cases: 1
- What it tests: Register a driver, assign role `driver`, enter the driver into a race successfully.
- Why it is needed: Proves the primary cross-module path works end-to-end (identity → role → domain action).
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Driver registration/role gating for race entry

2) Test case: `test_02_enter_race_fails_if_not_registered_or_not_driver`
- Cases: 1
- What it tests: Race entry is rejected if member is unregistered OR registered but not a driver.
- Why it is needed: Validates enforcement of integration business rules not covered inside `RaceManager`.
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Authorization rules for race entry

3) Test case: `test_03_record_result_adds_exact_prize_to_inventory`
- Cases: 1
- What it tests: Prize money recorded in Results is added exactly to Inventory cash.
- Why it is needed: Prevents cash/result desynchronization between Results and Inventory.
- Type of test: Integration (Results + Inventory)
- Feature checked: Prize-money cashflow

4) Test case: `test_04_mission_requires_mechanic_role`
- Cases: 1
- What it tests: A mission requiring `mechanic` is rejected without mechanic; succeeds after mechanic is registered and assigned.
- Why it is needed: Confirms mission readiness uses live crew role availability across modules.
- Type of test: Integration (Mission Planning + Registration + Crew Management)
- Feature checked: Mission role requirements

5) Test case: `test_05_sponsorship_payout_added_to_inventory`
- Cases: 1
- What it tests: Sponsor payout triggers at target wins and is added to Inventory cash.
- Why it is needed: Verifies custom-module reward flow integrates into system cash balance.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Sponsorship payout cashflow

Subtotal executed cases (file): 5

### File: integration/tests/test_race_entry_scenarios.py

6) Test case: `test_race_entry_succeeds_for_driver_role_variants`
- Cases: 3
- What it tests: Role normalization accepts driver role variants (case/whitespace) for race entry.
- Why it is needed: Prevents integration breakage due to minor input normalization differences.
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Driver role normalization for race entry

7) Test case: `test_race_entry_fails_if_member_not_registered`
- Cases: 3
- What it tests: Entry is blocked when the member ID is not present in Registration.
- Why it is needed: Ensures “must register first” is consistently enforced.
- Type of test: Integration (Registration + Race Management)
- Feature checked: Registration gate for race entry

8) Test case: `test_race_entry_fails_if_registered_but_not_driver`
- Cases: 2
- What it tests: Entry is blocked for registered members who have a non-driver role.
- Why it is needed: Ensures roles actually control permissions in the integrated workflow.
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Role-based access control for race entry

9) Test case: `test_race_entry_records_driver_and_car_ids`
- Cases: 1
- What it tests: Race entry stores the correct driver_id and car_id in Race Management.
- Why it is needed: Prevents mismatched IDs breaking later downstream logic (results, cash, missions).
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Race entry data integrity

10) Test case: `test_duplicate_race_entry_same_driver_and_car_is_rejected`
- Cases: 1
- What it tests: Duplicate driver+car entry into the same race is rejected.
- Why it is needed: Prevents double-counted participation or confusing entry lists.
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Race entry uniqueness constraints

11) Test case: `test_two_drivers_can_enter_same_race_with_different_cars`
- Cases: 1
- What it tests: Multiple valid drivers can enter the same race with different cars.
- Why it is needed: Ensures multi-participant race scenarios work.
- Type of test: Integration (Registration + Crew Management + Race Management)
- Feature checked: Multi-entry race participation

12) Test case: `test_list_entries_across_races_returns_all_entries`
- Cases: 1
- What it tests: `RaceManager.list_entries()` returns all entries across races.
- Why it is needed: Ensures integration reporting/inspection can aggregate entries correctly.
- Type of test: Integration (Race Management + upstream gating)
- Feature checked: Race entry aggregation

Subtotal executed cases (file): 12

### File: integration/tests/test_results_inventory_cashflow.py

13) Test case: `test_prize_money_added_exactly_once`
- Cases: 6
- What it tests: Multiple prize values are applied once and exactly to Inventory.
- Why it is needed: Catches off-by-one/double-application issues in cashflow logic.
- Type of test: Integration (Results + Inventory)
- Feature checked: Prize-money cashflow (single win)

14) Test case: `test_cumulative_prizes_match_inventory_cash`
- Cases: 3
- What it tests: Multiple recorded wins accumulate correctly into Inventory cash.
- Why it is needed: Confirms totals remain consistent after many races.
- Type of test: Integration (Results + Inventory)
- Feature checked: Prize-money cashflow (cumulative)

15) Test case: `test_results_history_count_tracks_number_of_recorded_races`
- Cases: 1
- What it tests: Results history length equals number of recorded outcomes.
- Why it is needed: Ensures results audit/history is reliable for downstream reporting.
- Type of test: Integration (Results + Inventory)
- Feature checked: Results tracking/history

16) Test case: `test_driver_ranking_updates_with_wins_and_total_prize`
- Cases: 1
- What it tests: Rankings increment wins and total prize money correctly.
- Why it is needed: Verifies standings data stays consistent with recorded wins.
- Type of test: Integration (Results + Inventory)
- Feature checked: Driver rankings

17) Test case: `test_multiple_winners_cash_tracks_sum_of_all_prizes`
- Cases: 4
- What it tests: Inventory cash increases correctly regardless of which driver wins.
- Why it is needed: Prevents cashflow logic from accidentally depending on winner identity.
- Type of test: Integration (Results + Inventory)
- Feature checked: Prize-money cashflow (multi-winner)

Subtotal executed cases (file): 15

### File: integration/tests/test_mission_role_integration.py

18) Test case: `test_mission_attempt_respects_required_roles`
- Cases: 9
- What it tests: Mission readiness matches combinations of required roles vs assigned roles.
- Why it is needed: Ensures mission gating behaves correctly across multiple role configurations.
- Type of test: Integration (Mission Planning + Registration + Crew Management)
- Feature checked: Mission role-gating matrix

19) Test case: `test_mission_roles_are_case_insensitive`
- Cases: 3
- What it tests: Mechanic role normalization (case/whitespace) still satisfies mission requirements.
- Why it is needed: Prevents false mission rejections due to input formatting.
- Type of test: Integration (Mission Planning + Registration + Crew Management)
- Feature checked: Role normalization for missions

20) Test case: `test_mission_missing_roles_reports_duplicates`
- Cases: 1
- What it tests: Missing role list includes duplicates when multiple of a role are needed.
- Why it is needed: Ensures UI/integration can give accurate feedback about what’s missing.
- Type of test: Integration (Mission Planning + Crew Management)
- Feature checked: Missing-role reporting

21) Test case: `test_mission_succeeds_after_registering_and_assigning_missing_role`
- Cases: 1
- What it tests: A previously failing mission becomes startable after adding the required role.
- Why it is needed: Validates that mission gating responds to changes in crew state.
- Type of test: Integration (Mission Planning + Registration + Crew Management)
- Feature checked: Dynamic mission readiness

Subtotal executed cases (file): 14

### File: integration/tests/test_sponsorship_inventory_integration.py

22) Test case: `test_sponsor_payout_triggers_on_target_win_and_adds_cash`
- Cases: 5
- What it tests: For multiple target win thresholds, payout triggers exactly at the target and cash updates.
- Why it is needed: Prevents “payout too early/late” contract logic bugs.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Sponsorship contract completion

23) Test case: `test_sponsor_payout_amount_added_exactly`
- Cases: 3
- What it tests: Different payout amounts are added exactly to Inventory.
- Why it is needed: Ensures payout calculation isn’t hard-coded or misapplied.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Payout amount correctness

24) Test case: `test_sponsor_contract_fulfills_once_and_then_requires_new_sign`
- Cases: 1
- What it tests: After fulfillment, contract is cleared and another win without signing fails.
- Why it is needed: Prevents repeated payouts from a completed contract.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Contract lifecycle / fulfillment reset

25) Test case: `test_re_signing_sponsor_resets_progress`
- Cases: 1
- What it tests: Signing the same sponsor again resets win progress without affecting Inventory cash.
- Why it is needed: Ensures re-contracting behaves deterministically and does not accidentally mutate cash state.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Contract progress reset

26) Test case: `test_win_progress_increments_before_payout`
- Cases: 2
- What it tests: Progress increments correctly for wins recorded before target and does not change Inventory cash before payout.
- Why it is needed: Confirms progress tracking is accurate and prevents early/incorrect cash mutation.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Win progress tracking

27) Test case: `test_zero_payout_contract_does_not_change_inventory_cash`
- Cases: 1
- What it tests: A zero-payout contract still completes but does not change cash.
- Why it is needed: Prevents accidental cash changes when payout is zero.
- Type of test: Integration (Sponsorships + Inventory)
- Feature checked: Edge-case payout handling

Subtotal executed cases (file): 13

### File: integration/tests/test_garage_upgrades_inventory_integration.py

28) Test case: `test_upgrade_purchase_deducts_cash_and_updates_stats`
- Cases: 4
- What it tests: Each default upgrade deducts the correct cash and updates car stats.
- Why it is needed: Validates the contract between Garage Upgrades and Inventory/stat application.
- Type of test: Integration (Garage Upgrades + Inventory)
- Feature checked: Upgrade purchase + stat application

29) Test case: `test_upgrade_purchase_rejected_if_insufficient_cash_and_no_state_change`
- Cases: 4
- What it tests: Insufficient cash rejects purchase and does not change cash or car state.
- Why it is needed: Prevents partial state updates on failed purchases.
- Type of test: Integration (Garage Upgrades + Inventory)
- Feature checked: Upgrade affordability + atomicity

30) Test case: `test_multiple_upgrades_stack_stat_boosts`
- Cases: 1
- What it tests: Multiple upgrades stack boosts on the car.
- Why it is needed: Ensures repeat purchases compose correctly.
- Type of test: Integration (Garage Upgrades + Inventory)
- Feature checked: Upgrade stacking

31) Test case: `test_upgrade_deducts_exact_cost_from_inventory`
- Cases: 1
- What it tests: Cash deduction equals the exact upgrade cost.
- Why it is needed: Catches rounding/cost computation issues.
- Type of test: Integration (Garage Upgrades + Inventory)
- Feature checked: Cash deduction correctness

Subtotal executed cases (file): 10

### File: integration/tests/test_end_to_end_workflows.py

32) Test case: `test_end_to_end_race_sponsor_optional_damage_and_repair`
- Cases: 4
- What it tests: Full workflow across modules: registration, role assignment, race entry, results cash award, sponsor payout (conditional), optional damage and repair mission, and finally a garage upgrade.
- Why it is needed: Provides confidence that the core business workflow behaves correctly when multiple modules are chained together.
- Type of test: End-to-end integration scenario (Registration + Crew + Race + Results + Inventory + Sponsorships + Missions + Garage)
- Feature checked: Full workflow orchestration

33) Test case: `test_end_to_end_repair_rejected_without_mechanic`
- Cases: 1
- What it tests: Repair mission gating fails when no mechanic exists, even if a driver exists.
- Why it is needed: Ensures “damaged car requires mechanic” rule is enforceable in integrated flows.
- Type of test: End-to-end integration scenario (Registration + Crew + Inventory + Mission Planning)
- Feature checked: Repair gating

Subtotal executed cases (file): 5

## Suite Summary

- Total executed test cases: 74
- Coverage by feature area:
  - Registration → role assignment gating
  - Driver-only race entry + entry integrity
  - Results → Inventory prize cashflow + rankings
  - Missions role readiness (including duplicates/case normalization)
  - Sponsorship payouts → Inventory cashflow + contract lifecycle
  - Garage upgrade purchases → cash deduction + car stat updates
  - Full end-to-end workflow orchestration across multiple modules
