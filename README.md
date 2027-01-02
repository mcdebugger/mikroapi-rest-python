# mikroapi-rest

This is simple library to provide REST API client to access Mikrotik RouterOS devices

### IP cloud (public IP, DDNS name)

```python
from mikroapi import AsyncMikrotikRESTAPI

async with AsyncMikrotikRESTAPI(host="192.0.2.1", username="api", password="***") as api:
    cloud = await api.ip.cloud.get()
    print(cloud.public_address, cloud.dns_name)

    await api.ip.cloud.set(ddns_enabled="yes")
    await api.ip.cloud.force_update()
```

### Active PPP sessions

```python
from mikroapi import AsyncMikrotikRESTAPI

async with AsyncMikrotikRESTAPI(host="192.0.2.1", username="api", password="***") as api:
    sessions = await api.ppp.active.all()
    for s in sessions:
        print(s.name, s.service, s.address, s.caller_id, s.uptime)

    mine = await api.ppp.active.filter(name="maksim")
```

- `filter(**kwargs)` passes its arguments straight to RouterOS as query
  parameters: `filter(name="maksim")` → `GET /rest/ppp/active?name=maksim`.
  For a hyphenated RouterOS key use `**{'caller-id': 'AA:BB:CC:DD:EE:FF'}`.
- `caller_id` is the RouterOS `caller-id` field (the peer's MAC or address);
  `address` is the IP assigned to the session.
- `uptime` is RouterOS's own duration string (`2h15m30s`), not a timedelta.

### Removing records

```python
from mikroapi import AsyncMikrotikRESTAPI

async with AsyncMikrotikRESTAPI(host="192.0.2.1", username="api", password="***") as api:
    addresses = api.ip.firewall.address_list

    await addresses.remove("*18")                 # DELETE /rest/ip/firewall/address-list/*18
    await addresses.remove_many(["*A", "*B"])     # one POST /rest/ip/firewall/address-list/remove
```

- `remove()` and `remove_many()` take a `.id` string or a model returned by
  `all()` / `filter()`, so `await addresses.remove(entry)` works.
- A missing or already-removed id makes `remove()` raise `MikrotikAPIError`
  with `error == 404`.
- `remove_many()` sends one request: `POST <menu>/remove` with
  `{".id": "*A,*B"}` (RouterOS's comma-separated multi-record form).
  `remove_many([])` sends nothing and returns `None`.
- `remove_many()` is all-or-nothing: if any id in the list is invalid the
  router answers `400 invalid internal item number`, `MikrotikAPIError` is
  raised and **none** of the listed records are removed. Fix the list (e.g.
  re-read it with `all()`) and call again — the failing call changed nothing.

### RouterOS and RouterBOOT upgrade

```python
from mikroapi import AsyncMikrotikRESTAPI

async with AsyncMikrotikRESTAPI(host="192.0.2.1", username="api", password="***") as api:
    # update settings (channel: stable / testing / long-term / development)
    await api.system.package.update.set(channel="stable", check_certificate=True)

    # check for updates (router caps the command at ~60 s, so wait up to 65 s)
    state = await api.system.package.update.check_for_updates(timeout=65)
    print(state.installed_version, "->", state.latest_version, "|", state.status)

    # download only (reboot manually later)
    state = await api.system.package.update.download(timeout=65)
    print(state.status)  # "Downloaded, please reboot router to upgrade it"

    # or download and install in one step (the router reboots by itself)
    await api.system.package.update.install()

    # RouterBOOT / bootloader (applied on the next reboot)
    await api.system.routerboard.upgrade()
    await api.system.reboot()
```

Notes:

- `install()` and `reboot()` return `None`: RouterOS reboots and drops the HTTP
  connection before answering, and the client treats that disconnect as success.
  Both also accept an optional `timeout=`; with the default they return after at
  most ~30 s while the router keeps going, so pass `timeout=65` if you want to
  wait for the router's own answer.
- A router that cannot be reached at all (`ConnectError`, `ConnectTimeout`)
  still raises — only a connection dropped mid-request counts as success.
- `check_for_updates()`, `download()` and `cancel()` return the refreshed
  `SystemPackageUpdate` (`status` tells you what happened, e.g.
  `System is already up to date`).
- Those three take an optional `timeout=` (seconds) that overrides the client
  default (30 s) for that one POST. Use `timeout=65` so the router's own ~60 s
  limit answers first.
- RouterOS caps a REST command at ~60 s and keeps running it even after the
  client disconnects. If you still get `httpx.ReadTimeout`, the command is most
  likely running on the router — poll
  `await api.system.package.update.get()` for the result.
- A download that takes longer than ~60 s will not finish inside one REST
  call: use `install()` (the router downloads and reboots by itself) or run
  `/system/package/update/download` from a router-side script on a scheduler.
- `set()` posts RouterOS's `set` action (`POST /system/package/update/set`)
  and re-reads the state, because `/system/package/update` rejects PATCH with
  `400 missing or invalid resource identifier`.
