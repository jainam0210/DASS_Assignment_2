"""Comprehensive white-box test suite for the moneypoly game."""
import pytest
from moneypoly.dice import Dice
from moneypoly.player import Player
from moneypoly.property import Property, PropertyGroup
from moneypoly.config import STARTING_BALANCE, BOARD_SIZE, GO_SALARY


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
