import sys
import types

import pytest


class FakeResponse:
    def __init__(self, body="", status=200, headers=None):
        self.body, self.status, self.headers = body, status, headers


# `workers` only exists inside the Cloudflare runtime, so stand in for it.
workers = types.ModuleType("workers")
workers.WorkerEntrypoint = type("WorkerEntrypoint", (), {})
workers.Response = FakeResponse
workers.fetch = None  # each test patches entry.fetch
sys.modules["workers"] = workers

KEY = "RGAPI-super-secret-key"
PUUID = "my-puuid"


@pytest.fixture
def make_match():
    def make(win=True, remake=False, kills=5, deaths=2, assists=7, minions=180, jungle=20,
             duration=1200, start_ms=1_765_800_000_000, champion="Ahri", position="JUNGLE", queue=420):
        # 7 item slots, 0 = empty
        items = {f"item{n}": i for n, i in enumerate([3153, 0, 6672, 0, 0, 0, 3364])}
        return {"info": {
            "queueId": queue,
            "gameMode": "CLASSIC",
            "teams": [
                {"teamId": 100, "objectives": {"dragon": {"kills": 3}, "baron": {"kills": 1}}},
                {"teamId": 200, "objectives": {"dragon": {"kills": 0}, "baron": {"kills": 0}}},
            ],
            "gameDuration": duration,
            "gameStartTimestamp": start_ms,
            "participants": [
                {"puuid": "someone-else", "championName": "Zed", "win": not win,
                 "gameEndedInEarlySurrender": remake, "kills": 0, "deaths": 9, "assists": 0,
                 "totalMinionsKilled": 1, "neutralMinionsKilled": 0,
                 "teamId": 200, "teamPosition": position, "totalDamageDealtToChampions": 9000},
                {"puuid": "teammate", "championName": "Lux", "teamId": 100, "teamPosition": "MIDDLE",
                 "kills": 15, "totalDamageDealtToChampions": 30000},
                {"puuid": PUUID, "championName": champion, "win": win,
                 "gameEndedInEarlySurrender": remake, "kills": kills, "deaths": deaths,
                 "assists": assists, "totalMinionsKilled": minions, "neutralMinionsKilled": jungle,
                 "teamId": 100, "teamPosition": position, "totalDamageDealtToChampions": 10000,
                 "visionScore": 31, "largestMultiKill": 2, **items},
            ],
        }}
    return make
