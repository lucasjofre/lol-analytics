# lol-summary worker

Cloudflare Python Worker. Every 15 minutes it pulls my last 10 games from
Riot Match-V5 and stores them in KV; the iOS widget reads them back.

| Route | What it does |
|---|---|
| cron `*/15 * * * *` | refetch the last 10 games into KV |
| `GET /summary` | the stored games as JSON (`[]` before the first run) |
| `GET /refresh` | same as `/summary`, but refetches first - at most once per 60s, otherwise it just returns the stored games |

Each game: `time` (UTC ISO, game start), `champion`, `icon` (Data Dragon image URL),
`result` (`win`/`loss`/`remake`), `kills`, `deaths`, `assists`, `cs_per_min`,
`opponent_icon` (enemy in my role, `null` without roles), `kill_participation` and
`damage_share` (0 to 1, of my team), `mode`, `duration` (seconds), `damage`, `vision`,
`dragons` and `barons` (my team's), `multikill` (largest, 2 = double), `items` (image URLs).
Newest first.

`/summary` and `/refresh` are public (no token). The Riot key is only ever a
Worker secret: it is not in `wrangler.toml`, not in KV, and not in any
response. `/refresh` has a cooldown because anyone with the URL can call it.

## Tests

```bash
cd worker
uv sync
uv run pytest
```

## Deploy

One-time setup (needs Node and a Cloudflare account):

```bash
cd worker
uv sync
npx wrangler login
npx wrangler kv namespace create KV
```

Paste the `id` it prints into `kv_namespaces` in `wrangler.toml`. Set `RIOT_ID`
and `REGION` there too if they differ (`REGION` is the Match-V5 routing region:
`americas`, `europe` or `asia`, not `br1`).

```bash
npx wrangler secret put RIOT_API_KEY   # paste your personal key when prompted
uv run pywrangler deploy
```

Check it (use the `*.workers.dev` URL the deploy prints):

```bash
curl https://lol-summary.<your-subdomain>.workers.dev/refresh   # first fill, don't wait for cron
curl https://lol-summary.<your-subdomain>.workers.dev/summary
```

Watch the cron and any Riot errors with `npx wrangler tail`.

## Local run

```bash
echo 'RIOT_API_KEY=RGAPI-...' > .dev.vars   # gitignored
uv run pywrangler dev --test-scheduled
curl "http://localhost:8787/cdn-cgi/local/scheduled?cron=*+*+*+*+*"   # fire the cron
curl http://localhost:8787/summary
```
