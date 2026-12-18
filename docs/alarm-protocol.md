# Sonora alarm protocol v1 (TV ⇄ phone / PC)

Status: **final for v1**, tested end to end on QE43Q7FAAUXUZ (2025, Tizen 10, MSF server 2.0.25) with Sonora TV 2.3.0
and a PC client, 18.12.2026: `get`, `tracks`, `put`, `fire`, `stop`, list restore — all as described below.
Owner: Sonora Tizen (TV side). Clients: Sonora PC, Sonora Android, Sonora iOS.
No secrets in this document. Author: Anvarxon Faxriddinov (Фахриддинов Анвархон) · made with Claude AI.

The alarms live **on the TV** (localStorage). The TV is the source of truth; clients read and replace the list.

## 1. Transport: Samsung Multiscreen (MSF) app-to-app channel

* The TV app `SnrTvApp01.Sonora` is the channel **host** of `uz.sonora.alarm` while it runs.
* Client URL: `ws://<tv-ip>:8001/api/v2/channels/uz.sonora.alarm?name=<base64(device name)>`
  (`wss://<tv-ip>:8002/...` works the same; the TV certificate is self-signed — pin it on first use).
* No token, no on-screen prompt is needed for this channel (unlike `samsung.remote.control`).

> **Important (verified): send canonical-case handshake headers.** The TV answers `101` to any handshake,
> but silently never joins a client whose headers are lower-case (`connection`, `upgrade`,
> `sec-websocket-key`, `sec-websocket-version`). Such a client gets no `ms.channel.connect`, and every emit is
> answered with `ms.error "can't find which Channel I'm in"`.
> **Node's built-in `WebSocket` (undici, Node 22+/Electron main process) sends lower-case headers and does NOT work.**
> Working clients: the `ws` npm package, Chromium/Electron renderer `WebSocket`, OkHttp (Android),
> `URLSessionWebSocketTask` / Network.framework (iOS), .NET `ClientWebSocket`, Python `websockets`, or a raw
> handshake with `Upgrade`, `Connection`, `Sec-WebSocket-Key`, `Sec-WebSocket-Version`. `permessage-deflate`
> in the offer is harmless (the TV ignores it).

**Keep-alive:** the TV sends a WebSocket *ping* every ~5 s and drops a client that does not answer with *pong*
(after ~30 s). Every normal WebSocket library answers pings by itself; a hand-written client must do it.

### Joining

1. Open the socket. The TV sends `ms.channel.connect` with `data.clients[]` (each has `id`, `attributes.name`
   (base64), `isHost`) and `data.id` (your client id), then `ms.channel.ready`.
2. If no client has `isHost: true`, Sonora is not open on the TV: launch it (§4) and wait for
   `ms.channel.clientConnect` with `isHost: true` (or reconnect) — up to 15 s.
3. `ms.channel.clientDisconnect` with `isHost: true` — Sonora was closed.

### Messages

Every client → TV message:

```json
{"method":"ms.channel.emit","params":{"event":"alarm.get","data":"{\"v\":1}","to":"host"}}
```

`data` is always a **JSON string** with `v: 1`. The TV answers with the same shape; the frames clients receive look like
`{"event":"alarm.list","data":"<JSON string>","from":"<host id>"}`. Parse `data` if it is a string (it always is from Sonora).

## 2. Events

| Client sends | TV does | TV replies |
| --- | --- | --- |
| `alarm.get {v}` | — | `alarm.list` to the sender |
| `alarm.put {v, alarms:[…]}` | validates, replaces the whole list, saves, re-arms | `alarm.list` to **all** clients (so other open clients update), or `alarm.error` to the sender |
| `alarm.fire {v, id, test?}` | starts that alarm now (see dedupe). TV 2.3.1+: `test: true` — a check ring (not recorded, no dedupe, a one-time alarm stays on); in standby → `alarm.error tv_off`, nothing rings. **Send `test` only if `alarm.list.tv.app` ≥ 2.3.1**: an older TV ignores it and rings the real alarm. A one-time alarm (`days: []`) switches itself off | `alarm.state` to all (+ `alarm.list` to all if a one-time alarm was switched off). Unknown id, already ringing or within the 10-min dedupe → only `alarm.state` (nothing new rings) |
| `alarm.stop {v}` | stops the ringing alarm (TV 2.3.2+: also cancels a `waiting` one) | `alarm.state` to all |
| `alarm.tracks {v, source}` | reads the songs of one source (for "pick songs" screens) | `alarm.tracks` to the sender, or `alarm.error` |

The TV also sends `alarm.state` to all clients whenever ringing starts, is snoozed or stops, and `alarm.list` when
the list is changed with the remote.

### `alarm.list`

```json
{ "v": 1,
  "tv": { "name": "43", "model": "QE43Q7FAAUXUZ", "ip": "192.168.1.89", "app": "2.3.0" },
  "now": 1797566888170,
  "alarms": [ …alarm objects… ],
  "sources": [ …source objects… ],
  "caps": { "tvVolume": true, "systemAlarm": true } }
```

`now` is the TV clock (ms) — show a warning if it differs from the phone by more than 2 minutes.
`caps.tvVolume: false` — the TV cannot change its own volume; `volume`/`volumeStart` then mean Sonora's own level (see below).

### `alarm.state`

`{ "v":1, "ringing": "<id>" | null, "snoozedUntil": <ms> | null, "snoozedId": "<id>" | null, "testing": "<id>" | null, "waiting": "<id>" | null }`

TV 2.3.1+: `testing` — a `test: true` ring is going on; `waiting` — the alarm is due but the TV is in standby (turned
off with the remote, no sound): it starts ringing (full `ringMin`) as soon as the TV is turned on, if that happens within
`ringMin` minutes of its time. A ringing alarm stops when the TV is turned off with the remote.
TV 2.3.2+: `alarm.stop`, switching the alarm off or removing it cancels a `waiting` alarm (`alarm.state` with `waiting: null`). TV 2.3.1 does not.

### `alarm.error`

`{ "v":1, "code": "bad_request" | "too_many" | "storage_full" | "unavailable" | "tv_off", "message": "…" }`

`unavailable` — only for `alarm.tracks`: the source could not be read now (no network, Yandex not signed in, no USB
drive, 25 s timeout). A failed `alarm.put` leaves the list on the TV unchanged.

### `alarm.tracks`

Request: `{ "v":1, "source": { "type": "playlist", "id": "123456:1003" } }` — any source from `alarm.list.sources`
except `sound` and `tracks`. Answer (to the sender only, up to 500 songs):

```json
{ "v": 1, "source": { "type": "playlist", "id": "123456:1003" },
  "tracks": [ { "id": "ym:50964720", "title": "Shape Of You", "artist": "J.Fla", "duration": 173 } ] }
```

`duration` is in seconds. Use the `id`, `title`, `artist` of the picked songs as `items` of a `tracks` source (below).

## 3. Objects

### Alarm

```json
{ "id": "a1b2c3", "enabled": true, "label": "Work",
  "time": "07:00", "days": [1,2,3,4,5],
  "source": { "type": "playlist", "id": "123456:1003", "title": "Morning" },
  "shuffle": true,
  "volume": 25, "volumeStart": 5, "rampMin": 3,
  "ringMin": 30, "snoozeMin": 10,
  "updatedAt": 1797566888170 }
```

| Field | Range | Meaning |
| --- | --- | --- |
| `id` | 1–40 chars `[A-Za-z0-9_-]` | new alarm: client makes one (`"p" + Date.now().toString(36)`) |
| `enabled` | bool | |
| `label` | ≤ 40 chars | optional |
| `time` | `"HH:MM"` 24 h | TV local time |
| `days` | ISO weekdays 1..7 (Mon = 1, Sun = 7); `[]` = once | "once" switches itself off after ringing |
| `source` | see below | music |
| `shuffle` | bool | only for this alarm; does not change the player setting |
| `volume` | 0–100 | peak **TV volume**; `0` = do not touch the TV volume |
| `volumeStart` | 0–100, ≤ `volume` | TV volume at the start of the ramp. With `volume: 0` it is the start in % of Sonora's own level |
| `rampMin` | 0–15 | minutes from `volumeStart` to `volume`; 0 = at once |
| `ringMin` | 1–120 | rings this long without an answer, then stops by itself |
| `snoozeMin` | 5–30 | OK on the ringing screen |
| `updatedAt` | ms | informational |

The TV clamps out-of-range numbers instead of rejecting them. Unknown fields are dropped.
More than 30 alarms → `alarm.error too_many`.

### Source (both in `alarm.source` and in `alarm.list.sources`)

| `type` | `id` | Meaning |
| --- | --- | --- |
| `favorites` | — | Yandex "Мне нравится" |
| `playlist` | `"<uid>:<kind>"` | a Yandex playlist (own or "made for you") |
| `wave` | — | "Моя волна" |
| `chart` | — | Yandex chart |
| `usb` | folder path, or absent = all music on the USB drive | backup |
| `sound` | — | built-in chime (always works, no network) |
| `tracks` | — | **songs picked one by one** (from one or several sources): `items: [{id, title, artist}]`, 1–100 songs |

A `tracks` source looks like `{ "type": "tracks", "title": "Выбранные песни: 2", "items": [ {"id":"ym:50964720",
"title":"Shape Of You","artist":"J.Fla"}, … ] }`. Song ids: `ym:<number>` (Yandex) or a USB file id — take them from
`alarm.tracks`. Items the TV cannot resolve are dropped; a `tracks` source with no songs left makes the alarm invalid
(`bad_request`). `title` is made by the TV (one song → "title — artist").
`tracks` never appears in `alarm.list.sources` (it is built from them).

`alarm.list.sources[]` items also have `title`, optional `count` (tracks) and `group`
(`"mine"` | `"made"` | `"other"` | `"usb"` | `"builtin"`) — show them in this order; the chime and USB are backups.
A client must only offer sources from this list (= "music from inside Sonora").

## 4. Launching and waking the TV

* **Sonora closed, TV on:** `POST http://<tv-ip>:8001/api/v2/applications/SnrTvApp01.Sonora` (body `{}`),
  answer `200 true`; then join the channel (retry up to 15 s). `GET` the same URL → `{"running":…, "visible":…}`.
  A body sent with the POST is **not** delivered to the app (tested) — use `alarm.fire` after joining.
* **TV turned off with the remote (tested 18.12.2026, QE43Q7FA, Sonora TV 2.3.0):** the TV goes to *network
  standby*. `GET /api/v2/` still answers, with `device.PowerState: "standby"`; Sonora keeps running in the background
  (`running: true, visible: false`) and answers on the channel — **but no sound comes out** and the screen stays off.
  * Wake-on-LAN (broadcast `<subnet>.255` and `255.255.255.255`, and unicast to the TV IP; ports 9 and 7; 3 times,
    1 s apart; MAC = `device.wifiMac`) did **not** turn it on from this state, nor did
    `POST …/applications/SnrTvApp01.Sonora` (answers `true`, TV stays in standby). `tizen.power` does not exist on the TV.
  * Should work, **not tested by us**: `KEY_POWER` over the TV's remote-control channel
    (`wss://<tv-ip>:8002/api/v2/channels/samsung.remote.control?name=<base64>`, `ms.remote.control` / `Click`).
    The TV asks the person once to allow the client and gives it a token that the client keeps and sends next time.
  * So, in a client: `PowerState: "standby"` → `KEY_POWER` (remote channel); `:8001` does not answer at all (deep
    standby) → WoL (needs **«Power On with Mobile» / «Включение с мобильного устройства» = On**, Settings → All
    Settings → Connection → Network → Expert Settings), wait up to 25 s; then, once `PowerState` is `"on"`: launch
    Sonora if it is not visible, join, `alarm.fire`.
  * Do not `alarm.fire` while `PowerState` is `"standby"`. TV 2.3.0 rings silently then; TV 2.3.1+ keeps the alarm
    `waiting` and rings when the TV is turned on.
* **Auto-ring rule:** Sonora started within 15 min after an alarm's time rings it by itself (no `alarm.fire` needed).
* **«Test now» buttons:** send `alarm.fire {test: true}` (TV 2.3.1+). Without it `alarm.fire` rings the **real** alarm
  (it counts for the dedupe, a one-time alarm switches off, it rings up to `ringMin` minutes). A client must never fire by itself an alarm whose time passed more than
  15 minutes ago.
* **Dedupe:** the TV rings each alarm id at most once per 10 minutes, whatever the trigger
  (its own timer, `alarm.fire`, the 15-min rule).
* **Editing does not re-arm:** a `put` that keeps an alarm's `time`, `days` and `enabled` keeps its `updatedAt`
  and its schedule (so an alarm about to ring is not skipped); changing any of them re-arms it.
* **Volume:** with `caps.tvVolume` the TV volume goes `volumeStart → volume` over `rampMin`; with `volume: 0` the TV
  volume is not touched and Sonora's own level goes from `volumeStart` % to 100 %. After the alarm the TV volume
  stays at `volume` (the person can turn it down with the remote); Sonora's own level returns to 100 %.

## 5. Discovery (clients)

SSDP `M-SEARCH` for `urn:samsung.com:device:RemoteControlReceiver:1` (or DIAL), then
`GET http://<ip>:8001/api/v2/` → `device.name`, `device.modelName`, `device.wifiMac`, `id`. Remember the TV by `id`.
Phone and TV must be on the same Wi-Fi network.

## 6. Who can wake the TV

* the TV itself, if Sonora is open and the TV is **not** turned off with the remote (night mode — screen black,
  Sonora runs and has sound). Tested: turned off with the remote, Sonora runs but is silent;
* Sonora PC, if it is running (`KEY_POWER` or WoL → launch → `alarm.fire`, see §4 — the wake step is not verified yet);
* Sonora Android (exact alarm → the same wake steps);
* a SmartThings routine (optional, for people who already use SmartThings);
* iPhone can edit alarms but cannot run code at a set time.
