from conftest import PUUID
from summary import summarize


def test_fields_for_my_participant_only(make_match):
    row = summarize(make_match(champion="Ahri", kills=5, deaths=2, assists=7), PUUID, "16.24.1")
    assert (row["champion"], row["kills"], row["deaths"], row["assists"]) == ("Ahri", 5, 2, 7)


def test_cs_per_min_counts_lane_and_jungle_minions(make_match):
    # (180 + 20) cs over 20 minutes
    assert summarize(make_match(minions=180, jungle=20, duration=1200), PUUID, "16.24.1")["cs_per_min"] == 10.0


def test_cs_per_min_rounds_to_two_places(make_match):
    assert summarize(make_match(minions=100, jungle=0, duration=1900), PUUID, "16.24.1")["cs_per_min"] == 3.16


def test_win_and_loss(make_match):
    assert summarize(make_match(win=True), PUUID, "16.24.1")["result"] == "win"
    assert summarize(make_match(win=False), PUUID, "16.24.1")["result"] == "loss"


def test_remake_is_not_a_loss(make_match):
    assert summarize(make_match(win=False, remake=True), PUUID, "16.24.1")["result"] == "remake"


def test_time_is_game_start_in_utc(make_match):
    assert summarize(make_match(start_ms=1_765_800_000_000), PUUID, "16.24.1")["time"] == "2025-12-15T12:00:00+00:00"


def test_icon_url_uses_data_dragon_spelling(make_match):
    row = summarize(make_match(champion="FiddleSticks"), PUUID, "16.24.1")
    assert row["champion"] == "FiddleSticks"
    assert row["icon"] == "https://ddragon.leagueoflegends.com/cdn/16.24.1/img/champion/Fiddlesticks.png"


def test_opponent_is_the_enemy_in_my_role(make_match):
    cdn = "https://ddragon.leagueoflegends.com/cdn/16.24.1/img"
    assert summarize(make_match(), PUUID, "16.24.1")["opponent_icon"] == f"{cdn}/champion/Zed.png"
    assert summarize(make_match(position=""), PUUID, "16.24.1")["opponent_icon"] is None


def test_shares_are_of_my_team(make_match):
    row = summarize(make_match(kills=5, assists=7), PUUID, "16.24.1")
    assert row["kill_participation"] == 0.6  # (5 + 7) of 5 + 15 team kills
    assert (row["damage"], row["damage_share"]) == (10000, 0.25)


def test_mode_names_known_queues(make_match):
    assert summarize(make_match(queue=420), PUUID, "16.24.1")["mode"] == "Ranked Solo"
    assert summarize(make_match(queue=1234), PUUID, "16.24.1")["mode"] == "CLASSIC"


def test_objectives_vision_multikill_and_items(make_match):
    row = summarize(make_match(), PUUID, "16.24.1")
    assert (row["dragons"], row["barons"], row["vision"], row["multikill"], row["duration"]) == (3, 1, 31, 2, 1200)
    assert [url.rsplit("/", 1)[1] for url in row["items"]] == ["3153.png", "6672.png", "3364.png"]
