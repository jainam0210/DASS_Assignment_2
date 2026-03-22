# White-Box Testing Report - MoneyPoly Codebase

## Project Information
- **Project Name:** MoneyPoly
- **Testing Framework:** pytest
- **Test File:** `whitebox/tests/test_moneypoly.py`

---

## Error 1: Dice Roll Range (Lines 21-22 in dice.py)

**Date:** 2026-03-22
**File:** `moneypoly/dice.py`
**Lines Modified:** 21-22

### Test Cases Added:
1. `test_dice_initialization()` - Verifies dice start with zero values and zero streak counter.
2. `test_dice_reset()` - Ensures reset() properly clears all dice state.
3. `test_dice_roll_returns_total()` - Confirms roll() returns sum within expected range (2-12).
4. `test_dice_roll_range()` - **[FAILING TEST]** Tests that individual die values fall within standard dice range (1-6).
5. `test_dice_is_doubles()` - Validates doubles detection logic for matching dice values.
6. `test_dice_total()` - Verifies total() correctly sums die1 and die2.
7. `test_dice_doubles_streak_increments()` - Tests doubles streak counter logic.
8. `test_dice_describe()` - Ensures describe() produces correct formatted output.

### Error Discovery:
The `test_dice_roll_range()` test failed after 100 rolls, revealing that dice values were constrained to 1-5 instead of the standard 1-6 range. The test used a loop of 100 iterations to ensure statistical coverage, and consistently found die values of 5 but never 6.

### Root Cause:
In `dice.py` lines 21-22, the `roll()` method used `random.randint(1, 5)` which generates values from 1 to 5 inclusive. Standard six-sided dice should generate values from 1 to 6.

### Fix Applied:
Changed `random.randint(1, 5)` to `random.randint(1, 6)` on both lines 21 and 22 to match standard dice behavior. This ensures the maximum roll is 12 (6+6) instead of 10 (5+5).

**Impact:** This bug affected game balance, making high rolls impossible and reducing the average movement distance per turn by approximately 16.7%.

**Time Taken:** 18 minutes

---

## Error 2: PropertyGroup Monopoly Detection (Line 83 in property.py)

**Date:** 2026-03-22
**File:** `moneypoly/property.py`
**Lines Modified:** 83

### Test Cases Added:
9. `test_property_group_initialization()` - Verifies property groups start empty with correct name/color.
10. `test_property_group_add_property()` - Tests adding properties to a group and bidirectional linking.
11. `test_property_group_add_duplicate_property()` - Ensures duplicate additions are prevented.
12. `test_property_group_all_owned_by_single_owner()` - Tests monopoly detection when one player owns all properties.
13. `test_property_group_all_owned_by_mixed_owners()` - **[FAILING TEST]** Tests that mixed ownership correctly returns False for all players.
14. `test_property_group_all_owned_by_partial_ownership()` - **[FAILING TEST]** Tests partial ownership returns False (player owns 2 of 3 properties).
15. `test_property_group_all_owned_by_none()` - Validates None player returns False.
16. `test_property_group_size()` - Tests size() returns correct property count.
17. `test_property_group_get_owner_counts()` - Verifies ownership distribution calculation.

### Error Discovery:
The `test_property_group_all_owned_by_mixed_owners()` and `test_property_group_all_owned_by_partial_ownership()` tests both failed. When a player owned only some properties in a group (not all), the method incorrectly returned `True` instead of `False`. This is a critical monopoly detection bug that would allow rent doubling when the player doesn't actually own the complete color group.

### Root Cause:
In `property.py` line 83, the `all_owned_by()` method used `any(p.owner == player for p in self.properties)` which checks if ANY property is owned by the player. However, the method name and docstring clearly indicate it should check if ALL properties are owned by the player. This is a classic logic error using the wrong quantifier.

### Fix Applied:
Changed `any()` to `all()` on line 83. The corrected expression `all(p.owner == player for p in self.properties)` now properly checks that every single property in the group is owned by the specified player before returning True.

**Impact:** This bug allowed players to receive doubled rent when they owned only partial color groups. In Monopoly rules, rent should only double when a player owns ALL properties of a color. This bug gave unfair economic advantages and broke game balance.

**Time Taken:** 20 minutes

---

## Error 3: Player GO Salary Not Awarded When Passing GO (Lines 40-53 in player.py)

**Date:** 2026-03-22
**File:** `moneypoly/player.py`
**Lines Modified:** 46-52

### Test Cases Added:
18. `test_player_initialization_defaults()` - Verifies Player initializes with correct defaults (balance, position, jail state).
19. `test_player_add_and_deduct_money_happy_path()` - Tests normal balance updates for add/deduct paths.
20. `test_player_add_money_negative_raises()` - Ensures input validation rejects negative additions.
21. `test_player_deduct_money_negative_raises()` - Ensures input validation rejects negative deductions.
22. `test_player_is_bankrupt_threshold()` - Checks bankruptcy threshold behavior at balance $\le 0$.
23. `test_player_move_simple_no_wrap_no_go_salary()` - Verifies the non-wrapping move branch does not award GO salary.
24. `test_player_move_landing_on_go_awards_salary()` - Validates GO salary is awarded when landing exactly on GO.
25. `test_player_move_passing_go_awards_salary_even_if_not_landing()` - **[FAILING TEST]** Regression test: wrapping past GO must award GO salary even if final position is not 0.
26. `test_player_go_to_jail_sets_state_and_status_line()` - Validates jail state transition and status string includes the jail indicator.

### Error Discovery:
The test `test_player_move_passing_go_awards_salary_even_if_not_landing()` highlighted that a player who *passed* GO (wrapped around the board) did not receive `GO_SALARY` unless they landed exactly on GO. With the pre-fix logic, starting at `BOARD_SIZE - 2` and moving 3 steps wrapped to position 1 but did not award salary.

### Root Cause:
In `player.py`, the `move()` method checked `if self.position == 0` after applying modulo arithmetic. This only detects the case where the player lands on GO, but misses the case where the player passes GO and ends on a non-zero square.

### Fix Applied:
Updated `move()` to store `old_position` before movement and award `GO_SALARY` when `old_position + steps >= BOARD_SIZE`. This correctly covers both landing on GO and passing GO during wrap-around.

**Impact:** Players were not consistently paid when passing GO, reducing expected income and breaking core Monopoly-style rules.

**Time Taken:** 17 minutes

---

## Error 4: Bank.collect() Accepts Negative Amounts (Lines 14-20 in bank.py)

**Date:** 2026-03-22
**File:** `moneypoly/bank.py`
**Lines Modified:** 19-20

### Test Cases Added:
27. `test_bank_initial_balance()` - Verifies the bank starts with `BANK_STARTING_FUNDS`.
28. `test_bank_collect_positive_increases_balance()` - Covers the normal collect path for positive amounts.
29. `test_bank_collect_negative_is_ignored()` - **[FAILING TEST]** Regression: confirms negative amounts are ignored as stated in the `collect()` docstring.
30. `test_bank_pay_out_happy_path_reduces_funds()` - Tests a valid payout decreases funds and returns the payout amount.
31. `test_bank_pay_out_zero_or_negative_returns_zero_and_no_change()` - Covers the non-positive payout branch and ensures it is a no-op.
32. `test_bank_pay_out_insufficient_funds_raises()` - Ensures payouts beyond bank reserves raise `ValueError`.
33. `test_bank_give_loan_tracks_loans_and_credits_player()` - Validates the loan path: player credited and loan totals tracked.
34. `test_bank_give_loan_non_positive_does_nothing()` - Covers the non-positive loan branch and ensures it does nothing.

### Error Discovery:
`test_bank_collect_negative_is_ignored()` failed because calling `collect(-100)` reduced the bank's funds even though the method docstring explicitly says negative amounts are ignored.

### Root Cause:
In `bank.py`, `collect()` unconditionally executed `self._funds += amount` and `self._total_collected += amount`, so negative amounts decreased reserves and total collected.

### Fix Applied:
Added a guard clause `if amount <= 0: return` to ensure negative (and zero) amounts are ignored, matching the documented behavior.

**Impact:** A negative “collection” could incorrectly drain bank reserves, which breaks financial invariants and can destabilize game economy.

**Time Taken:** 16 minutes

---

## Error 5: Bank.give_loan() Does Not Reduce Bank Funds (Lines 42-51 in bank.py)

**Date:** 2026-03-22
**File:** `moneypoly/bank.py`
**Lines Modified:** 49

### Test Cases Added:
35. `test_bank_give_loan_reduces_bank_funds()` - **[FAILING TEST]** Added to verify `give_loan()` reduces the bank's funds as specified by the method docstring.

### Error Discovery:
`test_bank_give_loan_reduces_bank_funds()` failed because after issuing a loan, `bank.get_balance()` remained unchanged, even though the loan amount was credited to the player.

### Root Cause:
In `bank.py`, `give_loan()` credited the player and recorded the loan, but never subtracted the loan amount from `self._funds`.

### Fix Applied:
Added `self._funds -= amount` inside `give_loan()` for valid (positive) loan amounts.

**Impact:** The bank could issue unlimited loans without decreasing reserves, breaking financial invariants and inflating the in-game economy.

**Time Taken:** 14 minutes

---

## Error 6: Player.net_worth() Ignores Property Values (Line 36 in player.py)

**Date:** 2026-03-22
**File:** `moneypoly/player.py`
**Lines Modified:** 38-39

### Test Cases Added:
36. `test_player_net_worth_without_properties_equals_balance()` - Added to verify the normal path: net worth equals balance when no properties are owned.
37. `test_player_net_worth_includes_property_values()` - **[FAILING TEST]** Added as a regression to ensure property purchase values contribute to total net worth.
38. `test_player_net_worth_multiple_properties_sum()` - Added to validate aggregation over multiple properties.

### Error Discovery:
`test_player_net_worth_includes_property_values()` failed because `net_worth()` returned only the player's cash balance and ignored the value of owned properties.

### Root Cause:
In `player.py`, `net_worth()` returned `self.balance` directly despite the docstring stating it returns the player's total net worth. This also affects ranking/winner logic which relies on `net_worth()`.

### Fix Applied:
Updated `net_worth()` to return `balance + sum(property.price for property in self.properties)` (using a safe `getattr` for robustness).

**Impact:** Player rankings and end-game winner determination could be incorrect because property holdings were not reflected in net worth.

**Time Taken:** 15 minutes

---

## Error 7: Game.find_winner() Picks Lowest Net Worth Player (Line 362 in game.py)

**Date:** 2026-03-22
**File:** `moneypoly/game.py`
**Lines Modified:** 362

### Test Cases Added:
39. `test_game_find_winner_empty_players_returns_none()` - Added to cover the branch where the player list is empty.
40. `test_game_find_winner_returns_highest_net_worth_player()` - **[FAILING TEST]** Regression: ensures `find_winner()` returns the player with the highest net worth.

### Error Discovery:
`test_game_find_winner_returns_highest_net_worth_player()` failed because the game selected the player with the smaller net worth when two players had different property holdings.

### Root Cause:
In `game.py`, `find_winner()` used `min(self.players, key=lambda p: p.net_worth())` even though the docstring states it should return the highest net worth player.

### Fix Applied:
Replaced `min(...)` with `max(...)` so the winner is correctly determined by maximum net worth.

**Impact:** The game could declare the wrong winner at the end of a match and mis-rank standings that rely on `find_winner()`.

**Time Taken:** 13 minutes

---

## Error 8: Bankruptcy Cleanup Does Not Reset Property Houses (Lines 343-356 in game.py)

**Date:** 2026-03-22
**File:** `moneypoly/game.py`
**Lines Modified:** 349-352

### Test Cases Added:
41. `test_game_check_bankruptcy_resets_property_houses()` - **[FAILING TEST]** Added to validate that when a player is eliminated, released properties are fully reset (owner cleared, mortgage cleared, and houses set back to 0).

### Error Discovery:
`test_game_check_bankruptcy_resets_property_houses()` failed because after `_check_bankruptcy()` ran, `prop.owner` and `prop.is_mortgaged` were reset, but `prop.houses` remained non-zero.

### Root Cause:
In `game.py`, `_check_bankruptcy()` releases properties by clearing `owner` and `is_mortgaged` only, but does not clear `houses`, leaving stale build-state on unowned properties.

### Fix Applied:
Added `prop.houses = 0` during bankruptcy cleanup to fully reset property state.

**Impact:** Properties returned to the bank could incorrectly retain houses, affecting rent calculations and future purchases.

**Time Taken:** 14 minutes

---

## Error 9: Game.buy_property() Rejects Exact-Funds Purchase (Lines 134-147 in game.py)

**Date:** 2026-03-22
**File:** `moneypoly/game.py`
**Lines Modified:** 139

### Test Cases Added:
42. `test_game_buy_property_insufficient_funds_fails()` - Added to cover the normal failure path when `balance < price`.
43. `test_game_buy_property_exact_funds_succeeds()` - **[FAILING TEST]** Regression: verifies purchasing succeeds when `balance == price` and results in correct ownership and balance updates.

### Error Discovery:
`test_game_buy_property_exact_funds_succeeds()` failed because the game printed “cannot afford” and returned `False` even when the player's balance equaled the property price.

### Root Cause:
In `game.py`, `buy_property()` used `if player.balance <= prop.price:` which incorrectly treats the exact-funds case (`balance == price`) as unaffordable.

### Fix Applied:
Changed the condition to `if player.balance < prop.price:` so exact-funds purchases are allowed.

**Impact:** Players could be incorrectly prevented from buying properties they can afford, altering gameplay flow and strategy.

**Time Taken:** 12 minutes

---

## Additional Test Coverage (Tests 44–61)

These tests were added to broaden white-box coverage beyond the previously fixed errors. Each test targets a specific branch, state transition, or edge condition in stable (non-interactive) logic.

44. `test_property_is_available_conditions` - Validates `Property.is_available()` across owner/unowned/mortgaged branches.
45. `test_property_get_rent_zero_when_mortgaged` - Ensures mortgaged properties return `0` rent (important edge-case branch).
46. `test_property_get_rent_doubles_on_monopoly` - Confirms monopoly logic doubles rent when all in-group properties share the same owner.
47. `test_property_get_rent_not_doubled_without_monopoly` - Guards against accidental rent-doubling when group ownership is split.
48. `test_property_mortgage_and_unmortgage_flow` - Covers mortgage/unmortgage state transitions and idempotency (second call returns `0`).

49. `test_board_get_tile_type_special_and_property_and_blank` - Exercises multiple `Board.get_tile_type()` branches (special tiles, property tiles, and blank).
50. `test_board_get_property_at_valid_and_invalid` - Checks property lookup returns a `Property` for known locations and `None` otherwise.
51. `test_board_is_purchasable_logic` - Validates `Board.is_purchasable()` behavior across unowned/owned/mortgaged conditions.
52. `test_board_properties_owned_by_and_unowned_properties` - Ensures ownership list queries reflect assigned owners and update unowned counts.
53. `test_board_repr_includes_property_counts` - Sanity-checks `Board.__repr__` includes key summary fields for debugging/trace output.

54. `test_carddeck_draw_cycles_through_deck` - Confirms `CardDeck.draw()` wraps around after exhausting the deck.
55. `test_carddeck_peek_does_not_advance_index` - Ensures `peek()` is non-consuming (does not advance the internal index).
56. `test_carddeck_reshuffle_resets_index` - Covers reshuffle/reset behavior to prevent stale indices across cycles.
57. `test_carddeck_cards_remaining_counts_down_and_cycles` - Verifies `cards_remaining()` counts down and resets after full cycle.

58. `test_ui_format_currency_commas` - Validates currency formatting for both small and thousands values.
59. `test_ui_safe_int_input_valid` - Covers parsing path where user input is a valid integer.
60. `test_ui_safe_int_input_invalid_returns_default` - Covers exception/default path when user input is not an integer.
61. `test_ui_confirm_yes_and_no` - Verifies confirm prompt handling for both acceptance and rejection inputs.

---

## Error 10: Game.pay_rent() Does Not Credit Property Owner (Lines 92-108 in game.py)

**Date:** 2026-03-22
**File:** `moneypoly/game.py`
**Lines Modified:** 107

### Test Cases Added:
62. `test_game_pay_rent_transfers_to_owner()` - **[FAILING TEST]** Regression: verifies rent is deducted from the payer *and* credited to the property owner.
63. `test_game_pay_rent_mortgaged_no_money_moves()` - Validates the mortgaged-branch early return (no money moves).
64. `test_game_pay_rent_owner_none_no_effect()` - Covers the `owner is None` early return to prevent accidental deductions.

### Error Discovery:
The test `test_game_pay_rent_transfers_to_owner()` failed because the payer’s balance decreased by the rent, but the owner’s balance did not increase. The console message claimed a transfer occurred, but the game state did not reflect it.

### Root Cause:
In `game.py`, `pay_rent()` computed rent and called `player.deduct_money(rent)` but never credited `prop.owner` with the same amount.

### Fix Applied:
Added `prop.owner.add_money(rent)` immediately after deducting rent from the paying player.

**Impact:** Rent payments effectively destroyed money instead of transferring it, breaking core gameplay economics and making owners incorrectly poor.

**Time Taken:** 10 minutes

---

## Error 11: Jail Fine Not Deducted When Paying to Leave Jail (Lines 185-198 in game.py)

**Date:** 2026-03-22
**File:** `moneypoly/game.py`
**Lines Modified:** 191

### Test Cases Added:
65. `test_game_handle_jail_turn_pay_fine_deducts_player_and_credits_bank()` - **[FAILING TEST]** Regression: paying the fine must reduce player balance and increase bank funds.
66. `test_game_handle_jail_turn_use_card_releases_without_fine()` - Validates the card path releases the player without charging a fine.
67. `test_game_handle_jail_turn_decline_actions_increments_turns()` - Covers the decline path where jail turns increment and the player stays jailed.

### Error Discovery:
`test_game_handle_jail_turn_pay_fine_deducts_player_and_credits_bank()` failed because the bank collected the fine but the player's balance did not decrease.

### Root Cause:
In `_handle_jail_turn()`, the voluntary fine branch called `self.bank.collect(JAIL_FINE)` and released the player, but never called `player.deduct_money(JAIL_FINE)`.

### Fix Applied:
Added `player.deduct_money(JAIL_FINE)` before collecting the fine into the bank.

**Impact:** Players could leave jail without paying the fine, breaking the intended penalty and altering game balance.

**Time Taken:** 12 minutes
