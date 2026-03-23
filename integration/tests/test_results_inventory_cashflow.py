from __future__ import annotations

import pytest

from integration.tests.integration_helpers import record_win_and_apply_prize


@pytest.mark.parametrize("prize", [50, 100, 250, 500, 750, 1200])
def test_prize_money_added_exactly_once(results, inventory, prize):
    starting_cash = inventory.cash_balance

    record_win_and_apply_prize(
        results=results,
        inventory=inventory,
        race_id=f"Race-{prize}",
        winner_id="Aisha",
        prize_money=prize,
    )

    assert inventory.cash_balance == starting_cash + prize
    assert results.history()[-1].prize_awarded == prize


@pytest.mark.parametrize(
    "prizes",
    [
        [100, 200],
        [250, 250, 250],
        [50, 75, 125, 150],
    ],
)
def test_cumulative_prizes_match_inventory_cash(results, inventory, prizes):
    starting_cash = inventory.cash_balance

    for idx, prize in enumerate(prizes, start=1):
        record_win_and_apply_prize(
            results=results,
            inventory=inventory,
            race_id=f"R{idx}",
            winner_id="Aisha",
            prize_money=prize,
        )

    assert inventory.cash_balance == starting_cash + sum(prizes)


def test_results_history_count_tracks_number_of_recorded_races(results, inventory):
    assert len(results.history()) == 0

    record_win_and_apply_prize(results=results, inventory=inventory, race_id="R1", winner_id="A", prize_money=100)
    record_win_and_apply_prize(results=results, inventory=inventory, race_id="R2", winner_id="B", prize_money=200)

    assert len(results.history()) == 2


def test_driver_ranking_updates_with_wins_and_total_prize(results, inventory):
    record_win_and_apply_prize(results=results, inventory=inventory, race_id="R1", winner_id="Aisha", prize_money=300)
    record_win_and_apply_prize(results=results, inventory=inventory, race_id="R2", winner_id="Aisha", prize_money=200)

    ranking = results.get_driver_ranking("Aisha")
    assert ranking.wins == 2
    assert ranking.total_prize_money == 500


@pytest.mark.parametrize(
    "winner_id, prize",
    [
        ("Aisha", 100),
        ("Omar", 200),
        ("Aisha", 150),
        ("Omar", 50),
    ],
)
def test_multiple_winners_cash_tracks_sum_of_all_prizes(results, inventory, winner_id, prize):
    before = inventory.cash_balance

    record_win_and_apply_prize(
        results=results,
        inventory=inventory,
        race_id=f"Race-{winner_id}-{prize}",
        winner_id=winner_id,
        prize_money=prize,
    )

    assert inventory.cash_balance == before + prize
