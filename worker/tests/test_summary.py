from conftest import PUUID
from summary import summarize


def test_fields_for_my_participant_only(make_match):
    row = summarize(make_match(champion="Ahri", kills=5, deaths=2, assists=7), PUUID)
    assert (row["champion"], row["kills"], row["deaths"], row["assists"]) == ("Ahri", 5, 2, 7)


def test_cs_per_min_counts_lane_and_jungle_minions(make_match):
    # (180 + 20) cs over 20 minutes
    assert summarize(make_match(minions=180, jungle=20, duration=1200), PUUID)["cs_per_min"] == 10.0


def test_cs_per_min_rounds_to_two_places(make_match):
    assert summarize(make_match(minions=100, jungle=0, duration=1900), PUUID)["cs_per_min"] == 3.16


def test_win_and_loss(make_match):
    assert summarize(make_match(win=True), PUUID)["result"] == "win"
    assert summarize(make_match(win=False), PUUID)["result"] == "loss"


def test_remake_is_not_a_loss(make_match):
    assert summarize(make_match(win=False, remake=True), PUUID)["result"] == "remake"


def test_time_is_game_start_in_utc(make_match):
    assert summarize(make_match(start_ms=1_765_800_000_000), PUUID)["time"] == "2025-12-15T12:00:00+00:00"
