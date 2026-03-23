from __future__ import annotations

import pytest

from integration.tests.integration_helpers import record_sponsor_win_and_apply_payout


@pytest.mark.parametrize("target_wins", [1, 2, 3, 4, 5])
def test_sponsor_payout_triggers_on_target_win_and_adds_cash(sponsors, inventory, target_wins):
    sponsors.add_sponsor(name="NitroCorp", target_wins=target_wins, bonus_payout=300)
    sponsors.sign_sponsor("NitroCorp")

    start_cash = inventory.cash_balance

    # Wins before target -> no cash change
    for _ in range(target_wins - 1):
        payout = record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
        assert payout == 0
        assert inventory.cash_balance == start_cash

    # Win at target -> payout + cash increase
    payout = record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
    assert payout == 300
    assert inventory.cash_balance == start_cash + 300


@pytest.mark.parametrize("target_wins, payout", [(2, 100), (3, 250), (4, 400)])
def test_sponsor_payout_amount_added_exactly(sponsors, inventory, target_wins, payout):
    sponsors.add_sponsor(name="Octane", target_wins=target_wins, bonus_payout=payout)
    sponsors.sign_sponsor("Octane")

    start = inventory.cash_balance
    for _ in range(target_wins):
        last = record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)

    assert last == payout
    assert inventory.cash_balance == start + payout


def test_sponsor_contract_fulfills_once_and_then_requires_new_sign(sponsors, inventory):
    sponsors.add_sponsor(name="JetFuel", target_wins=1, bonus_payout=150)
    sponsors.sign_sponsor("JetFuel")

    start = inventory.cash_balance
    payout = record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
    assert payout == 150
    assert inventory.cash_balance == start + 150

    # Contract auto-clears; re-recording should raise without active sponsor
    with pytest.raises(Exception):
        sponsors.record_win()


def test_re_signing_sponsor_resets_progress(sponsors, inventory):
    sponsors.add_sponsor(name="Nitro", target_wins=3, bonus_payout=300)
    sponsors.sign_sponsor("Nitro")

    start_cash = inventory.cash_balance

    record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
    record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
    assert sponsors.wins_progress == 2
    assert inventory.cash_balance == start_cash

    sponsors.sign_sponsor("Nitro")
    assert sponsors.wins_progress == 0
    assert inventory.cash_balance == start_cash


@pytest.mark.parametrize("wins_recorded", [1, 2])
def test_win_progress_increments_before_payout(sponsors, inventory, wins_recorded):
    sponsors.add_sponsor(name="TrackCo", target_wins=3, bonus_payout=200)
    sponsors.sign_sponsor("TrackCo")

    start_cash = inventory.cash_balance

    for _ in range(wins_recorded):
        record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)

    assert sponsors.wins_progress == wins_recorded
    assert inventory.cash_balance == start_cash


def test_zero_payout_contract_does_not_change_inventory_cash(sponsors, inventory):
    sponsors.add_sponsor(name="FreePromo", target_wins=1, bonus_payout=0)
    sponsors.sign_sponsor("FreePromo")

    start = inventory.cash_balance
    payout = record_sponsor_win_and_apply_payout(sponsors=sponsors, inventory=inventory)
    assert payout == 0
    assert inventory.cash_balance == start
