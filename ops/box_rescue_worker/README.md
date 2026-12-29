# quant-box-rescue: reboot the trading box from outside when it goes silent

Two layers, so the box comes back without zuck, his laptop or a Claude session:

| Layer | Where | What it does |
|---|---|---|
| `Quant-BoxRecover` (`ops/box/box_recover.ps1`) | on the box, SYSTEM, boot + every 5 min | restarts the task behind any stale heartbeat, reboots the box (graceful, budgeted) on memory exhaustion, a missing desktop or a full wedge, and beats here |
| `quant-box-rescue` (this folder) | Cloudflare Worker, free plan, cron every 5 min | when the beats stop for 30 min, restarts the server through the Contabo API (starts it if stopped) |

Rails: 45 min between restarts, at most 3 per 24 h, and it gives up after 3 restarts in a row
with no beat back (then the fault is not something a reboot fixes). `PAUSED=1` stops it.
Nothing happens until the box has beaten once.

## Setup (once)

1. **Contabo** (only zuck can do this): Customer Control Panel, API page. Note the Client ID and
   Client Secret, and set an API password. The API user is the account login email.
2. **Cloudflare dashboard**: Workers & Pages, Create, Import a repository, pick this repo, root
   directory `ops/box_rescue_worker`, deploy.
3. In the worker: Settings, Variables and Secrets, add four **Secrets**:
   `CONTABO_CLIENT_ID`, `CONTABO_CLIENT_SECRET`, `CONTABO_API_USER`, `CONTABO_API_PASSWORD`.
   They live only in Cloudflare's secret store; never in chat, the repo (public) or a file.
4. On the box (elevated, the box Claude session can do it):
   `powershell -NoProfile -ExecutionPolicy Bypass -File ops\box\install_box_recover.ps1 -RescueUrl https://quant-box-rescue.<subdomain>.workers.dev`

Check: `GET https://quant-box-rescue.<subdomain>.workers.dev/status` shows `armed: true` and a
beat age under 5 minutes. On the box: `C:\ProgramData\QuantBox\recover\status.json`.

## Positions during a reboot

Open positions stay at the broker with their own stops. When the gateway comes back its RESTART
RECONCILE (`desks/mt5/mt5desk/order_door.py`) restores a stop on any position found without one.
The box's own reboots are graceful (`shutdown /r /t 120`); the rescuer's restart is used only when
the box has been unreachable for 30 minutes, so nothing on it is managing positions anyway.

## Tests

`node --test test/rescue.test.mjs` (worker) and `tests/ops/test_box_recover.py` (both layers).
