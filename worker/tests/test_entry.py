import asyncio
import json
import types

import pytest

import entry
from conftest import KEY, PUUID


class FakeKV:
    def __init__(self, data=None):
        self.data = data or {}

    async def get(self, key):
        return self.data.get(key)

    async def put(self, key, value):
        self.data[key] = value


class FakeRiotResponse:
    def __init__(self, body, status=200):
        self.body, self.status, self.ok = body, status, status < 400

    async def json(self):
        return self.body


@pytest.fixture
def env():
    return types.SimpleNamespace(KV=FakeKV(), RIOT_API_KEY=KEY, RIOT_ID="Humper#humpe", REGION="americas")


@pytest.fixture
def riot(monkeypatch, make_match):
    """Stub Riot: 12 matches exist, newest first; records every call."""
    ids = [f"BR1_{n}" for n in range(12)]
    calls = []

    async def fake_fetch(url, headers=None):
        calls.append((url, headers))
        if url.endswith("/api/versions.json"):
            return FakeRiotResponse(["16.24.1", "16.23.1"])
        if "by-riot-id/Humper/humpe" in url:
            return FakeRiotResponse({"puuid": PUUID})
        if f"by-puuid/{PUUID}/ids?count=10" in url:
            return FakeRiotResponse(ids[:10])
        match_id = url.rsplit("/", 1)[1]
        if match_id in ids:
            return FakeRiotResponse(make_match(champion=match_id))
        return FakeRiotResponse({}, status=404)

    monkeypatch.setattr(entry, "fetch", fake_fetch)
    return calls


def call(env, path):
    handler = entry.Default()
    handler.env = env
    return asyncio.run(handler.fetch(types.SimpleNamespace(url=f"https://x.workers.dev{path}")))


def test_scheduled_stores_last_10_newest_first(env, riot):
    handler = entry.Default()
    handler.env = env
    asyncio.run(handler.scheduled(None, None, None))
    games = json.loads(env.KV.data["summary"])
    assert [g["champion"] for g in games] == [f"BR1_{n}" for n in range(10)]
    assert set(games[0]) == {"time", "champion", "result", "kills", "deaths", "assists", "cs_per_min", "icon",
                             "opponent_icon", "kill_participation", "mode", "duration", "damage", "damage_share",
                             "vision", "dragons", "barons", "multikill", "items"}
    assert games[0]["icon"] == "https://ddragon.leagueoflegends.com/cdn/16.24.1/img/champion/BR1_0.png"


def test_key_is_sent_only_as_riot_header(env, riot):
    asyncio.run(entry.refresh(env))
    assert all(h == ({"X-Riot-Token": KEY} if ".api.riotgames.com" in url else None) for url, h in riot)
    assert not any(KEY in url for url, _ in riot)


def test_summary_returns_stored_json(env):
    env.KV.data["summary"] = '[{"champion": "Ahri"}]'
    res = call(env, "/summary")
    assert res.status == 200 and res.body == '[{"champion": "Ahri"}]'
    assert res.headers == {"content-type": "application/json"}


def test_summary_before_first_run_is_empty_list(env):
    assert call(env, "/summary").body == "[]"


def test_unknown_path_is_404(env):
    assert call(env, "/").status == 404
    assert call(env, "/admin").status == 404


def test_responses_and_storage_never_contain_the_key(env, riot):
    asyncio.run(entry.refresh(env))
    assert KEY not in json.dumps(env.KV.data)
    assert KEY not in call(env, "/summary").body


def test_refresh_fetches_then_returns_summary(env, riot):
    res = call(env, "/refresh")
    assert len(json.loads(res.body)) == 10
    assert len(riot) == 13  # account + ids + version + 10 matches


def test_refresh_inside_cooldown_does_not_call_riot(env, riot):
    call(env, "/refresh")
    riot.clear()
    res = call(env, "/refresh")
    assert riot == [] and len(json.loads(res.body)) == 10


def test_refresh_after_cooldown_calls_riot_again(env, riot):
    call(env, "/refresh")
    env.KV.data["refreshed_at"] = str(float(env.KV.data["refreshed_at"]) - entry.REFRESH_COOLDOWN - 1)
    riot.clear()
    call(env, "/refresh")
    assert len(riot) == 13


def test_riot_failure_keeps_old_summary_and_hides_the_key(env, monkeypatch):
    env.KV.data["summary"] = '["old"]'

    async def failing_fetch(url, headers):
        return FakeRiotResponse({}, status=403)

    monkeypatch.setattr(entry, "fetch", failing_fetch)
    with pytest.raises(RuntimeError) as err:
        asyncio.run(entry.refresh(env))
    assert KEY not in str(err.value)
    assert env.KV.data["summary"] == '["old"]'
