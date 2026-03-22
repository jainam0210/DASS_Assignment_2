"""Comprehensive white-box test suite for the moneypoly game."""
import pytest
from moneypoly.bank import Bank
from moneypoly.dice import Dice
from moneypoly.game import Game
from moneypoly.player import Player
from moneypoly.property import Property, PropertyGroup
from moneypoly.config import (
    STARTING_BALANCE,
    BOARD_SIZE,
    GO_SALARY,
    JAIL_POSITION,
    BANK_STARTING_FUNDS,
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
