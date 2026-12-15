from datetime import datetime, timezone


def summarize(match: dict, puuid: str) -> dict:
    """One Match-V5 payload -> the row the widget shows for `puuid`."""
    info = match["info"]
    me = next(p for p in info["participants"] if p["puuid"] == puuid)
    if me["gameEndedInEarlySurrender"]:
        result = "remake"  # `win` is false on a remake, but it isn't a loss
    else:
        result = "win" if me["win"] else "loss"
    cs = me["totalMinionsKilled"] + me["neutralMinionsKilled"]
    return {
        "time": datetime.fromtimestamp(info["gameStartTimestamp"] / 1000, timezone.utc).isoformat(),
        "champion": me["championName"],
        "result": result,
        "kills": me["kills"],
        "deaths": me["deaths"],
        "assists": me["assists"],
        "cs_per_min": round(cs / (info["gameDuration"] / 60), 2),
    }
