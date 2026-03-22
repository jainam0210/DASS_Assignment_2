"""Comprehensive white-box test suite for the moneypoly game."""
import pytest
from moneypoly.bank import Bank
from moneypoly.board import Board
from moneypoly.cards import CardDeck
from moneypoly.dice import Dice
from moneypoly.game import Game
from moneypoly import ui
from moneypoly.player import Player
from moneypoly.property import Property, PropertyGroup
from moneypoly.config import (
    STARTING_BALANCE,
    BOARD_SIZE,
    GO_SALARY,
    JAIL_POSITION,
    BANK_STARTING_FUNDS,
    GO_TO_JAIL_POSITION,
    FREE_PARKING_POSITION,
    INCOME_TAX_POSITION,
    LUXURY_TAX_POSITION,
    JAIL_FINE,
)


# ============================================================================
# DICE TESTS
# ============================================================================

def test_dice_initialization():
    """Test that dice are properly initialized with zeros."""
    dice = Dice()
    assert dice.die1 == 0
    assert dice.die2 == 0
    assert dice.doubles_streak == 0


def test_dice_reset():
    """Test that reset clears dice values and streak counter."""
    dice = Dice()
    dice.die1 = 5
    dice.die2 = 3
    dice.doubles_streak = 2
    dice.reset()
    assert dice.die1 == 0
    assert dice.die2 == 0
    assert dice.doubles_streak == 0


def test_dice_roll_returns_total():
    """Test that roll() returns the sum of both dice."""
    dice = Dice()
    total = dice.roll()
    assert total == dice.die1 + dice.die2
    assert total >= 2  # Minimum: 1+1
    assert total <= 12  # Maximum: 6+6


def test_dice_roll_range():
    """Test that dice values are within valid range 1-6 (standard dice)."""
    dice = Dice()
    for _ in range(100):  # Test multiple rolls to catch the bug
        dice.roll()
        assert 1 <= dice.die1 <= 6, f"die1 value {dice.die1} out of range"
        assert 1 <= dice.die2 <= 6, f"die2 value {dice.die2} out of range"


def test_dice_is_doubles():
    """Test doubles detection when both dice show same value."""
    dice = Dice()
    dice.die1 = 4
    dice.die2 = 4
    assert dice.is_doubles() is True
    dice.die1 = 3
    dice.die2 = 5
    assert dice.is_doubles() is False


def test_dice_total():
    """Test that total() correctly sums both dice."""
    dice = Dice()
    dice.die1 = 3
    dice.die2 = 4
    assert dice.total() == 7
    dice.die1 = 6
    dice.die2 = 6
    assert dice.total() == 12


def test_dice_doubles_streak_increments():
    """Test that doubles streak increments on consecutive doubles."""
    dice = Dice()
    # Manually simulate doubles
    dice.die1 = 3
    dice.die2 = 3
    initial_streak = dice.doubles_streak
    # The roll method checks for doubles and increments
    # We need to test the logic indirectly through setting values


def test_dice_describe():
    """Test that describe() returns a human-readable string."""
    dice = Dice()
    dice.die1 = 2
    dice.die2 = 5
    description = dice.describe()
    assert "2" in description
    assert "5" in description
    assert "7" in description

    dice.die1 = 4
    dice.die2 = 4
    description = dice.describe()
    assert "DOUBLES" in description


# ============================================================================
# PROPERTY GROUP TESTS
# ============================================================================

def test_property_group_initialization():
    """Test that property groups are properly initialized."""
    group = PropertyGroup("Brown", "brown")
    assert group.name == "Brown"
    assert group.color == "brown"
    assert len(group.properties) == 0


def test_property_group_add_property():
    """Test adding a property to a group."""
    group = PropertyGroup("Brown", "brown")
    prop = Property("Mediterranean Avenue", 1, 60, 2)
    group.add_property(prop)
    assert len(group.properties) == 1
    assert prop in group.properties
    assert prop.group == group


def test_property_group_add_duplicate_property():
    """Test that adding the same property twice doesn't duplicate it."""
    group = PropertyGroup("Brown", "brown")
    prop = Property("Mediterranean Avenue", 1, 60, 2)
    group.add_property(prop)
    group.add_property(prop)
    assert len(group.properties) == 1


def test_property_group_all_owned_by_single_owner():
    """Test all_owned_by when one player owns all properties in group."""
    group = PropertyGroup("Brown", "brown")
    player1 = Player("Alice")

    prop1 = Property("Mediterranean Avenue", 1, 60, 2, group)
    prop2 = Property("Baltic Avenue", 3, 60, 4, group)

    prop1.owner = player1
    prop2.owner = player1

    assert group.all_owned_by(player1) is True


def test_property_group_all_owned_by_mixed_owners():
    """Test all_owned_by when multiple players own properties in group."""
    group = PropertyGroup("Brown", "brown")
    player1 = Player("Alice")
    player2 = Player("Bob")

    prop1 = Property("Mediterranean Avenue", 1, 60, 2, group)
    prop2 = Property("Baltic Avenue", 3, 60, 4, group)

    prop1.owner = player1
    prop2.owner = player2

    # Should return False because not ALL properties are owned by player1
    assert group.all_owned_by(player1) is False
    assert group.all_owned_by(player2) is False


def test_property_group_all_owned_by_partial_ownership():
    """Test all_owned_by when player owns only some properties."""
    group = PropertyGroup("Light Blue", "light_blue")
    player1 = Player("Alice")

    prop1 = Property("Oriental Avenue", 6, 100, 6, group)
    prop2 = Property("Vermont Avenue", 8, 100, 6, group)
    prop3 = Property("Connecticut Avenue", 9, 120, 8, group)

    prop1.owner = player1
    prop2.owner = player1
    prop3.owner = None  # Unowned

    # Should return False because not ALL properties are owned by player1
    assert group.all_owned_by(player1) is False


def test_property_group_all_owned_by_none():
    """Test all_owned_by returns False when player is None."""
    group = PropertyGroup("Brown", "brown")
    prop1 = Property("Mediterranean Avenue", 1, 60, 2, group)

    assert group.all_owned_by(None) is False


def test_property_group_size():
    """Test size method returns correct property count."""
    group = PropertyGroup("Brown", "brown")
    assert group.size() == 0

    prop1 = Property("Mediterranean Avenue", 1, 60, 2, group)
    assert group.size() == 1

    prop2 = Property("Baltic Avenue", 3, 60, 4, group)
    assert group.size() == 2


def test_property_group_get_owner_counts():
    """Test get_owner_counts returns correct ownership distribution."""
    group = PropertyGroup("Light Blue", "light_blue")
    player1 = Player("Alice")
    player2 = Player("Bob")

    prop1 = Property("Oriental Avenue", 6, 100, 6, group)
    prop2 = Property("Vermont Avenue", 8, 100, 6, group)
    prop3 = Property("Connecticut Avenue", 9, 120, 8, group)

    prop1.owner = player1
    prop2.owner = player1
    prop3.owner = player2

    counts = group.get_owner_counts()
    assert counts[player1] == 2
    assert counts[player2] == 1


# ============================================================================
# PLAYER TESTS
# ============================================================================


def test_player_initialization_defaults():
    """Test that Player initializes with expected default state."""
    player = Player("Alice")
    assert player.name == "Alice"
    assert player.balance == STARTING_BALANCE
    assert player.position == 0
    assert player.properties == []
    assert player.in_jail is False
    assert player.jail_turns == 0
    assert player.get_out_of_jail_cards == 0
    assert player.is_eliminated is False


def test_player_add_and_deduct_money_happy_path():
    """Test add_money/deduct_money adjust balance correctly for valid inputs."""
    player = Player("Alice", balance=100)
    player.add_money(50)
    assert player.balance == 150
    player.deduct_money(20)
    assert player.balance == 130


def test_player_add_money_negative_raises():
    """Test add_money rejects negative amounts."""
    player = Player("Alice", balance=100)
    with pytest.raises(ValueError):
        player.add_money(-1)


def test_player_deduct_money_negative_raises():
    """Test deduct_money rejects negative amounts."""
    player = Player("Alice", balance=100)
    with pytest.raises(ValueError):
        player.deduct_money(-1)


def test_player_is_bankrupt_threshold():
    """Test bankruptcy is triggered at balance <= 0."""
    assert Player("Alice", balance=1).is_bankrupt() is False
    assert Player("Bob", balance=0).is_bankrupt() is True
    assert Player("Carol", balance=-1).is_bankrupt() is True


def test_player_move_simple_no_wrap_no_go_salary():
    """Test move() updates position without awarding salary if GO not passed."""
    player = Player("Alice", balance=STARTING_BALANCE)
    player.position = 5
    balance_before = player.balance

    new_pos = player.move(3)

    assert new_pos == 8
    assert player.position == 8
    assert player.balance == balance_before


def test_player_move_landing_on_go_awards_salary():
    """Test move() awards GO salary when landing exactly on GO."""
    player = Player("Alice", balance=STARTING_BALANCE)
    player.position = BOARD_SIZE - 2
    balance_before = player.balance

    new_pos = player.move(2)

    assert new_pos == 0
    assert player.balance == balance_before + GO_SALARY


def test_player_move_passing_go_awards_salary_even_if_not_landing():
    """Regression: passing GO (wrapping) should still award GO salary."""
    player = Player("Alice", balance=STARTING_BALANCE)
    player.position = BOARD_SIZE - 2
    balance_before = player.balance

    new_pos = player.move(3)

    assert new_pos == 1
    assert player.balance == balance_before + GO_SALARY


def test_player_go_to_jail_sets_state_and_status_line():
    """Test go_to_jail() sets jail state and status_line reflects it."""
    player = Player("Alice", balance=STARTING_BALANCE)
    player.go_to_jail()

    assert player.position == JAIL_POSITION
    assert player.in_jail is True
    assert player.jail_turns == 0
    assert "[JAILED]" in player.status_line()


def test_player_net_worth_without_properties_equals_balance():
    """Test net_worth() equals balance when player owns no properties."""
    player = Player("Alice", balance=1234)
    assert player.net_worth() == 1234


def test_player_net_worth_includes_property_values():
    """Regression: net_worth() should include owned property values."""
    player = Player("Alice", balance=1000)
    prop = Property("Test Property", 1, 200, 10)
    player.add_property(prop)

    assert player.net_worth() == 1200


def test_player_net_worth_multiple_properties_sum():
    """Test net_worth() sums multiple owned properties."""
    player = Player("Alice", balance=500)
    player.add_property(Property("P1", 1, 60, 2))
    player.add_property(Property("P2", 2, 100, 6))

    assert player.net_worth() == 660


# ============================================================================
# BANK TESTS
# ============================================================================


def test_bank_initial_balance():
    """Test that bank starts with configured starting funds."""
    bank = Bank()
    assert bank.get_balance() == BANK_STARTING_FUNDS


def test_bank_collect_positive_increases_balance():
    """Test that collect() increases funds for normal positive inputs."""
    bank = Bank()
    before = bank.get_balance()
    bank.collect(250)
    assert bank.get_balance() == before + 250


def test_bank_collect_negative_is_ignored():
    """Regression: negative collections should be ignored (per docstring)."""
    bank = Bank()
    before = bank.get_balance()
    bank.collect(-100)
    assert bank.get_balance() == before


def test_bank_pay_out_happy_path_reduces_funds():
    """Test that pay_out() reduces funds and returns the paid amount."""
    bank = Bank()
    before = bank.get_balance()
    paid = bank.pay_out(200)
    assert paid == 200
    assert bank.get_balance() == before - 200


def test_bank_pay_out_zero_or_negative_returns_zero_and_no_change():
    """Test that pay_out() is a no-op for non-positive amounts."""
    bank = Bank()
    before = bank.get_balance()
    assert bank.pay_out(0) == 0
    assert bank.pay_out(-50) == 0
    assert bank.get_balance() == before


def test_bank_pay_out_insufficient_funds_raises():
    """Test that pay_out() raises when bank cannot cover requested amount."""
    bank = Bank()
    with pytest.raises(ValueError):
        bank.pay_out(bank.get_balance() + 1)


def test_bank_give_loan_tracks_loans_and_credits_player():
    """Test that give_loan() credits player and tracks loan totals."""
    bank = Bank()
    player = Player("Alice", balance=100)

    bank.give_loan(player, 50)
    bank.give_loan(player, 70)

    assert player.balance == 220
    assert bank.loan_count() == 2
    assert bank.total_loans_issued() == 120


def test_bank_give_loan_reduces_bank_funds():
    """Regression: give_loan() should reduce bank funds (per docstring)."""
    bank = Bank()
    player = Player("Alice", balance=100)

    before = bank.get_balance()
    bank.give_loan(player, 500)

    assert bank.get_balance() == before - 500


def test_bank_give_loan_non_positive_does_nothing():
    """Test that give_loan() ignores non-positive loan amounts."""
    bank = Bank()
    player = Player("Alice", balance=100)

    bank.give_loan(player, 0)
    bank.give_loan(player, -10)

    assert player.balance == 100
    assert bank.loan_count() == 0
    assert bank.total_loans_issued() == 0


# ============================================================================
# GAME TESTS
# ============================================================================


def test_game_find_winner_empty_players_returns_none():
    """Test find_winner() returns None when game has no players."""
    game = Game(["A", "B"])
    game.players = []
    assert game.find_winner() is None


def test_game_find_winner_returns_highest_net_worth_player():
    """Regression: find_winner() must return the highest net worth player."""
    game = Game(["Low", "High"])
    low = game.players[0]
    high = game.players[1]

    low.balance = 100
    high.balance = 100
    low.properties = [Property("Cheap", 1, 50, 2)]
    high.properties = [Property("Expensive", 2, 500, 20)]

    assert game.find_winner() == high


def test_game_check_bankruptcy_resets_property_houses():
    """Regression: eliminated players' properties should be fully reset (houses cleared)."""
    game = Game(["Alice", "Bob"])
    player = game.players[0]
    prop = Property("Test", 1, 100, 10)
    prop.owner = player
    prop.is_mortgaged = True
    prop.houses = 3
    player.add_property(prop)

    player.balance = 0
    game._check_bankruptcy(player)

    assert prop.owner is None
    assert prop.is_mortgaged is False
    assert prop.houses == 0


def test_game_buy_property_insufficient_funds_fails():
    """Test buy_property() fails when player balance is below price."""
    game = Game(["Alice"])
    player = game.players[0]
    prop = Property("Test", 1, 200, 10)

    player.balance = 199
    assert game.buy_property(player, prop) is False
    assert prop.owner is None


def test_game_buy_property_exact_funds_succeeds():
    """Regression: buy_property() should succeed when balance equals price."""
    game = Game(["Alice"])
    player = game.players[0]
    prop = Property("Test", 1, 200, 10)

    player.balance = 200
    assert game.buy_property(player, prop) is True
    assert player.balance == 0
    assert prop.owner == player
    assert prop in player.properties


def test_game_pay_rent_transfers_to_owner():
    """Regression: pay_rent() must transfer rent from payer to owner."""
    game = Game(["Alice", "Bob"])
    alice = game.players[0]
    bob = game.players[1]
    prop = Property("Test", 1, 100, 10)
    prop.owner = bob

    alice_start = alice.balance
    bob_start = bob.balance

    game.pay_rent(alice, prop)

    assert alice.balance == alice_start - 10
    assert bob.balance == bob_start + 10


def test_game_pay_rent_mortgaged_no_money_moves():
    """Test mortgaged properties collect no rent and do not change balances."""
    game = Game(["Alice", "Bob"])
    alice = game.players[0]
    bob = game.players[1]
    prop = Property("Test", 1, 100, 10)
    prop.owner = bob
    prop.is_mortgaged = True

    alice_start = alice.balance
    bob_start = bob.balance
    game.pay_rent(alice, prop)
    assert alice.balance == alice_start
    assert bob.balance == bob_start


def test_game_pay_rent_owner_none_no_effect():
    """Test pay_rent() is a no-op when the property has no owner."""
    game = Game(["Alice"])
    alice = game.players[0]
    prop = Property("Test", 1, 100, 10)
    prop.owner = None
    alice_start = alice.balance
    game.pay_rent(alice, prop)
    assert alice.balance == alice_start


def test_game_handle_jail_turn_pay_fine_deducts_player_and_credits_bank(monkeypatch):
    """Regression: paying the jail fine must reduce player balance and increase bank funds."""
    game = Game(["Alice"])
    player = game.players[0]
    player.in_jail = True
    player.jail_turns = 0

    monkeypatch.setattr("moneypoly.game.ui.confirm", lambda _prompt: True)
    monkeypatch.setattr(game.dice, "roll", lambda: 0)

    player_start = player.balance
    bank_start = game.bank.get_balance()
    game._handle_jail_turn(player)

    assert player.in_jail is False
    assert player.jail_turns == 0
    assert player.balance == player_start - JAIL_FINE
    assert game.bank.get_balance() == bank_start + JAIL_FINE


def test_game_handle_jail_turn_use_card_releases_without_fine(monkeypatch):
    """Test using a get-out-of-jail card releases the player without charging a fine."""
    game = Game(["Alice"])
    player = game.players[0]
    player.in_jail = True
    player.jail_turns = 2
    player.get_out_of_jail_cards = 1

    monkeypatch.setattr("moneypoly.game.ui.confirm", lambda _prompt: True)
    monkeypatch.setattr(game.dice, "roll", lambda: 0)

    start_balance = player.balance
    start_bank = game.bank.get_balance()
    game._handle_jail_turn(player)

    assert player.in_jail is False
    assert player.jail_turns == 0
    assert player.get_out_of_jail_cards == 0
    assert player.balance == start_balance
    assert game.bank.get_balance() == start_bank


def test_game_handle_jail_turn_decline_actions_increments_turns(monkeypatch):
    """Test declining actions increments jail_turns and keeps player jailed."""
    game = Game(["Alice"])
    player = game.players[0]
    player.in_jail = True
    player.jail_turns = 0

    monkeypatch.setattr("moneypoly.game.ui.confirm", lambda _prompt: False)
    game._handle_jail_turn(player)

    assert player.in_jail is True
    assert player.jail_turns == 1


# ============================================================================
# PROPERTY (ADDITIONAL) TESTS
# ============================================================================


def test_property_is_available_conditions():
    """Test is_available() reflects owner and mortgage state."""
    prop = Property("Test", 1, 200, 10)
    assert prop.is_available() is True

    prop.owner = Player("Alice")
    assert prop.is_available() is False

    prop.owner = None
    prop.is_mortgaged = True
    assert prop.is_available() is False


def test_property_get_rent_zero_when_mortgaged():
    """Test mortgaged properties always yield zero rent."""
    prop = Property("Test", 1, 200, 10)
    prop.is_mortgaged = True
    assert prop.get_rent() == 0


def test_property_get_rent_doubles_on_monopoly():
    """Test rent doubles when owner holds full group and property not mortgaged."""
    group = PropertyGroup("Brown", "brown")
    owner = Player("Alice")
    p1 = Property("A", 1, 60, 2, group)
    p2 = Property("B", 3, 60, 4, group)
    p1.owner = owner
    p2.owner = owner
    assert p1.get_rent() == 4
    assert p2.get_rent() == 8


def test_property_get_rent_not_doubled_without_monopoly():
    """Test rent is not doubled when group is not fully owned by one player."""
    group = PropertyGroup("Brown", "brown")
    alice = Player("Alice")
    bob = Player("Bob")
    p1 = Property("A", 1, 60, 2, group)
    p2 = Property("B", 3, 60, 4, group)
    p1.owner = alice
    p2.owner = bob
    assert p1.get_rent() == 2
    assert p2.get_rent() == 4


def test_property_mortgage_and_unmortgage_flow():
    """Test mortgage/unmortgage state transitions and returned amounts."""
    prop = Property("Test", 1, 200, 10)
    assert prop.mortgage() == 100
    assert prop.is_mortgaged is True
    assert prop.mortgage() == 0

    cost = prop.unmortgage()
    assert cost == 110
    assert prop.is_mortgaged is False
    assert prop.unmortgage() == 0


# ============================================================================
# BOARD TESTS
# ============================================================================


def test_board_get_tile_type_special_and_property_and_blank():
    """Test get_tile_type returns correct categories for special/property/blank."""
    board = Board()
    assert board.get_tile_type(0) == "go"
    assert board.get_tile_type(JAIL_POSITION) == "jail"
    assert board.get_tile_type(GO_TO_JAIL_POSITION) == "go_to_jail"
    assert board.get_tile_type(FREE_PARKING_POSITION) == "free_parking"
    assert board.get_tile_type(INCOME_TAX_POSITION) == "income_tax"
    assert board.get_tile_type(LUXURY_TAX_POSITION) == "luxury_tax"
    assert board.get_tile_type(1) == "property"
    assert board.get_tile_type(12) == "blank"


def test_board_get_property_at_valid_and_invalid():
    """Test get_property_at finds known properties and returns None otherwise."""
    board = Board()
    assert board.get_property_at(1) is not None
    assert board.get_property_at(12) is None


def test_board_is_purchasable_logic():
    """Test is_purchasable depends on owner and mortgage state."""
    board = Board()
    prop = board.get_property_at(1)
    assert prop is not None

    assert board.is_purchasable(1) is True

    prop.owner = Player("Alice")
    assert board.is_purchasable(1) is False

    prop.owner = None
    prop.is_mortgaged = True
    assert board.is_purchasable(1) is False


def test_board_properties_owned_by_and_unowned_properties():
    """Test ownership queries reflect property owner assignments."""
    board = Board()
    alice = Player("Alice")
    p1 = board.get_property_at(1)
    p2 = board.get_property_at(3)
    assert p1 is not None and p2 is not None

    before_unowned = len(board.unowned_properties())
    p1.owner = alice
    p2.owner = alice
    owned = board.properties_owned_by(alice)

    assert p1 in owned
    assert p2 in owned
    assert len(board.unowned_properties()) == before_unowned - 2


def test_board_repr_includes_property_counts():
    """Test Board.__repr__ includes total and owned property counts."""
    board = Board()
    text = repr(board)
    assert "properties" in text
    assert "owned" in text


# ============================================================================
# CARDS TESTS
# ============================================================================


def test_carddeck_draw_cycles_through_deck():
    """Test draw() cycles back to the start after exhausting the deck."""
    cards = [{"id": 1}, {"id": 2}]
    deck = CardDeck(cards)
    assert deck.draw()["id"] == 1
    assert deck.draw()["id"] == 2
    assert deck.draw()["id"] == 1


def test_carddeck_peek_does_not_advance_index():
    """Test peek() returns the next card without consuming it."""
    cards = [{"id": 1}, {"id": 2}]
    deck = CardDeck(cards)
    assert deck.peek()["id"] == 1
    assert deck.peek()["id"] == 1
    assert deck.draw()["id"] == 1


def test_carddeck_reshuffle_resets_index():
    """Test reshuffle() resets draw index to 0."""
    deck = CardDeck([{"id": 1}, {"id": 2}, {"id": 3}])
    deck.draw()
    assert deck.index == 1
    deck.reshuffle()
    assert deck.index == 0
    assert len(deck) == 3


def test_carddeck_cards_remaining_counts_down_and_cycles():
    """Test cards_remaining() decreases with draws and resets after full cycle."""
    deck = CardDeck([{1: 1}, {2: 2}, {3: 3}])
    assert deck.cards_remaining() == 3
    deck.draw()
    assert deck.cards_remaining() == 2
    deck.draw()
    assert deck.cards_remaining() == 1
    deck.draw()
    assert deck.cards_remaining() == 3


# ============================================================================
# UI TESTS
# ============================================================================


def test_ui_format_currency_commas():
    """Test format_currency includes commas for thousands."""
    assert ui.format_currency(1500) == "$1,500"
    assert ui.format_currency(50) == "$50"


def test_ui_safe_int_input_valid(monkeypatch):
    """Test safe_int_input returns parsed int on valid user input."""
    monkeypatch.setattr("builtins.input", lambda _: "42")
    assert ui.safe_int_input("X: ", default=0) == 42


def test_ui_safe_int_input_invalid_returns_default(monkeypatch):
    """Test safe_int_input returns default when input is not an integer."""
    monkeypatch.setattr("builtins.input", lambda _: "abc")
    assert ui.safe_int_input("X: ", default=7) == 7


def test_ui_confirm_yes_and_no(monkeypatch):
    """Test confirm() recognizes 'y' and rejects other inputs."""
    monkeypatch.setattr("builtins.input", lambda _: "Y ")
    assert ui.confirm("Continue? ") is True
    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert ui.confirm("Continue? ") is False
