from datetime import datetime, timezone

# queueId -> label; any other queue shows Riot's gameMode string
QUEUES = {400: "Draft", 420: "Ranked Solo", 440: "Ranked Flex", 450: "ARAM", 480: "Swiftplay", 490: "Quickplay"}


def summarize(match: dict, puuid: str, version: str) -> dict:
    """One Match-V5 payload -> the row the widget shows for `puuid`."""
    info = match["info"]
    me = next(p for p in info["participants"] if p["puuid"] == puuid)
    if me["gameEndedInEarlySurrender"]:
        result = "remake"  # `win` is false on a remake, but it isn't a loss
    else:
        result = "win" if me["win"] else "loss"
    cs = me["totalMinionsKilled"] + me["neutralMinionsKilled"]
    # Match-V5 can say "FiddleSticks", but Data Dragon's file is "Fiddlesticks"
    icon = me["championName"].replace("FiddleSticks", "Fiddlesticks")
    cdn = f"https://ddragon.leagueoflegends.com/cdn/{version}/img"
    team = [p for p in info["participants"] if p["teamId"] == me["teamId"]]
    team_kills = sum(p["kills"] for p in team)
    team_damage = sum(p["totalDamageDealtToChampions"] for p in team)
    damage = me["totalDamageDealtToChampions"]
    objectives = next(t for t in info["teams"] if t["teamId"] == me["teamId"])["objectives"]
    # teamPosition is empty in modes without roles (ARAM), so there is no opponent
    opponent = next((p["championName"].replace("FiddleSticks", "Fiddlesticks") for p in info["participants"]
                     if p["teamId"] != me["teamId"] and p["teamPosition"] == me["teamPosition"] != ""), None)
    return {
        "time": datetime.fromtimestamp(info["gameStartTimestamp"] / 1000, timezone.utc).isoformat(),
        "champion": me["championName"],
        "icon": f"{cdn}/champion/{icon}.png",
        "result": result,
        "kills": me["kills"],
        "deaths": me["deaths"],
        "assists": me["assists"],
        "cs_per_min": round(cs / (info["gameDuration"] / 60), 2),
        "opponent_icon": f"{cdn}/champion/{opponent}.png" if opponent else None,
        # a remake can end with no team kills or damage at all
        "kill_participation": round((me["kills"] + me["assists"]) / team_kills, 2) if team_kills else 0,
        "mode": QUEUES.get(info["queueId"], info["gameMode"]),
        "duration": info["gameDuration"],
        "damage": damage,
        "damage_share": round(damage / team_damage, 2) if team_damage else 0,
        "vision": me["visionScore"],
        "dragons": objectives["dragon"]["kills"],
        "barons": objectives["baron"]["kills"],
        "multikill": me["largestMultiKill"],
        "items": [f"{cdn}/item/{me[f'item{n}']}.png" for n in range(7) if me[f"item{n}"]],
    }
