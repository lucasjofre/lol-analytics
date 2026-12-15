import json
import time
from urllib.parse import quote, urlparse

from summary import summarize
from workers import Response, WorkerEntrypoint, fetch

# /refresh is public, so this is what stops a stranger spending the key's Riot quota.
REFRESH_COOLDOWN = 60  # seconds


async def riot_get(env, path):
    resp = await fetch(
        f"https://{env.REGION}.api.riotgames.com{path}",
        headers={"X-Riot-Token": env.RIOT_API_KEY},
    )
    if not resp.ok:
        raise RuntimeError(f"Riot returned {resp.status} for {path}")  # never echo headers
    return await resp.json()


async def refresh(env):
    name, _, tag = env.RIOT_ID.partition("#")
    puuid = (await riot_get(env, f"/riot/account/v1/accounts/by-riot-id/{quote(name)}/{quote(tag)}"))["puuid"]
    ids = await riot_get(env, f"/lol/match/v5/matches/by-puuid/{puuid}/ids?count=10")
    # Data Dragon is public: plain fetch, so the Riot key is not sent to it
    version = (await (await fetch("https://ddragon.leagueoflegends.com/api/versions.json")).json())[0]
    games = [summarize(await riot_get(env, f"/lol/match/v5/matches/{i}"), puuid, version) for i in ids]
    await env.KV.put("summary", json.dumps(games))


class Default(WorkerEntrypoint):
    async def scheduled(self, controller, env, ctx):
        await refresh(self.env)  # the runtime passes env as None here

    async def fetch(self, request):
        path = urlparse(request.url).path
        if path not in ("/summary", "/refresh"):
            return Response("Not found", status=404)
        if path == "/refresh":
            last = await self.env.KV.get("refreshed_at")
            if not last or time.time() - float(last) >= REFRESH_COOLDOWN:
                await self.env.KV.put("refreshed_at", str(time.time()))
                await refresh(self.env)
        return Response(await self.env.KV.get("summary") or "[]", headers={"content-type": "application/json"})
