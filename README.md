<div align="center">

<img src="custom_components/pantry_compass/brand/icon.png" alt="Pantry Compass" width="96">

# Pantry Compass for Home Assistant

### Your pantry, on your dashboard.

![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.12%2B-18BCF2?style=for-the-badge&logo=homeassistant&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Install](https://img.shields.io/badge/Install-Marketplace%20%2F%20HACS-41BDF5?style=for-the-badge)
![IoT Class](https://img.shields.io/badge/IoT%20Class-Local%20Polling-475569?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-0.1.2-success?style=for-the-badge)

**A Home Assistant custom integration for Pantry Compass, the
self-hosted household food inventory. It adds pantry sensors and turns
each shopping list into a Home Assistant to-do list.**

[Overview](#overview) •
[Entities](#entities) •
[Requirements](#requirements) •
[Install](#install) •
[Updating](#updating) •
[Development](#development) •
[Roadmap](#roadmap)

</div>

---

## Overview

The integration polls one Pantry Compass endpoint for every sensor value
and uses the shopping-list endpoints for the to-do lists. Everything
stays on your network: Home Assistant talks to Pantry Compass over your
tailnet with a scoped API token, and nothing goes to a cloud service.

> [!TIP]
> Leave the **shopping** scope off the token if you only want the
> sensors. No to-do lists are created then.

### How It Fits Together

```mermaid
flowchart LR
    HA["Home Assistant<br/>Pantry Compass integration"]
    TS["Tailnet<br/>MagicDNS + HTTPS"]
    PC["Pantry Compass<br/>tailscale serve"]
    HA -->|"Bearer token, every 5 min"| TS --> PC
    PC -->|"Summary: counts, days, backups"| HA
    HA <-->|"Shopping list items"| PC

    style HA fill:#2563eb,color:#fff
    style TS fill:#475569,color:#fff
    style PC fill:#15803d,color:#fff
```

---

## Entities

All entities belong to one **Pantry Compass** service device.

### Sensors

| Entity | What it shows |
| :--- | :--- |
| `sensor.pantry_compass_expired_items` | Open batches past their date. The `items` attribute lists up to 20 (name, location, date). |
| `sensor.pantry_compass_expiring_soon` | Batches expiring within your "expiring soon" window (`expiring_until` attribute). |
| `sensor.pantry_compass_below_minimum` | Products under their minimum, plus status-tracked products marked low or out. |
| `sensor.pantry_compass_unknown_expiry` | Batches with no date. Disabled by default. |
| `sensor.pantry_compass_days_of_food` | Preparedness estimate in days: shelf-stable stock, expired excluded. |
| `sensor.pantry_compass_days_of_water` | The same for water. Unknown until household members are set up in Pantry Compass. |
| `sensor.pantry_compass_shopping_items_open` | Unticked items across active shopping lists. |
| `sensor.pantry_compass_notifications` | Active in-app notifications. |
| `sensor.pantry_compass_last_backup` | Time of the newest backup (diagnostic). |
| `binary_sensor.pantry_compass_backup_overdue` | On when there is no backup in the last 36 hours (diagnostic). |

### To-do Lists

| Entity | What it does |
| :--- | :--- |
| `todo.pantry_compass_<list>` | One per active shopping list. Add, rename, tick, untick, add a note and delete items. |

> [!NOTE]
> Ticking an item in Home Assistant is the same as ticking it in the
> app. Turning ticked items into a purchase stays in the app.

Data refreshes every 5 minutes by default (change it under the
integration's **Configure**). Changes made from Home Assistant refresh
straight away.

---

## Requirements

| Requirement | Detail |
| :--- | :--- |
| Pantry Compass | A version with API tokens (schema migration `accounts.0003_api_token`). |
| Home Assistant | 2025.12 or later. The integration icon shows on 2026.3 or later. |
| Network | Home Assistant must reach Pantry Compass. With Pantry Compass behind `tailscale serve`, Home Assistant must be on the same tailnet. |

### Put Home Assistant on the Tailnet

1. Install the **Tailscale** app (formerly add-on) in Home Assistant and sign it in to your tailnet.
2. Make Home Assistant resolve MagicDNS names. From the Terminal & SSH app:

```sh
ha dns options --servers dns://100.100.100.100
ha dns restart
```

3. Check that `https://<host>.<tailnet>.ts.net` opens from Home Assistant before adding the integration.

> [!IMPORTANT]
> Without step 2, setup fails with **Failed to connect** because Home
> Assistant cannot resolve the `ts.net` name, even though Tailscale is
> connected.

---

## Install

### Step 1 — Download the Integration

**Home Assistant 2026.11 and later (built-in Marketplace):** add
`https://github.com/cknight8740/ha-pantry-compass` as a custom
repository, download **Pantry Compass**, and restart Home Assistant.

**Earlier versions with HACS:** HACS > ⋮ > **Custom repositories**, add
the URL above with type **Integration**, download **Pantry Compass**,
then restart.

**Manual:** copy `custom_components/pantry_compass` into
`config/custom_components/` and restart.

### Step 2 — Create an API Token

In Pantry Compass, sign in as an owner, open **Users > API tokens**,
create a token named "Home Assistant" with the **read** and
**shopping** scopes, and copy it. It is shown only once.

### Step 3 — Add the Integration

**Settings > Devices & services > Add integration > Pantry Compass.**
Enter the `https://<host>.<tailnet>.ts.net` address and the token.

> [!TIP]
> If the token is revoked, Home Assistant raises a
> re-authentication prompt; paste a new token there. The entities and
> their history are kept.

---

## Updating

When the store offers an update, it appears under **Settings >
Updates**. Install it and restart Home Assistant.

> [!NOTE]
> The repository has no GitHub releases yet, so the store tracks
> commits and may take a while to notice a new one. How to force a
> check in the 2026.11 Marketplace has not been verified.

To update without the store, copy the latest code over the installed
copy from the Terminal & SSH app, then restart:

```sh
curl -sL https://github.com/cknight8740/ha-pantry-compass/archive/refs/heads/main.tar.gz | tar -xz -C /tmp
cp -r /tmp/ha-pantry-compass-main/custom_components/pantry_compass/. /config/custom_components/pantry_compass/
grep version /config/custom_components/pantry_compass/manifest.json
ha core restart
```

This replaces only the integration's code. The config entry, token and
entity history stay as they are.

---

## Security and Privacy

| Priority | Approach |
| :--- | :--- |
| Least privilege | A token reads the summary and changes shopping lists only; every other Pantry Compass endpoint refuses it. |
| Revocable access | Tokens are revoked in Pantry Compass under **Users > API tokens**. |
| Stored credentials | The token lives in Home Assistant's config entry storage, like other integration credentials. |
| Diagnostics | Downloaded diagnostics redact the token and the URL. |
| Network | Traffic stays on your tailnet over HTTPS; nothing is exposed to the internet. |
| Audit | Shopping-list changes are recorded in Pantry Compass as made by the owner who created the token. |

---

## Development

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
ruff check . && ruff format --check . && pytest
```

| Check | Runs in CI |
| :--- | :--- |
| hassfest | Home Assistant manifest, translations and brand validation |
| HACS action | Repository structure for HACS / Marketplace |
| pytest | Config flow, sensors and to-do list against a mocked API |

Changes go through pull requests with CI green. See
[CHANGELOG.md](CHANGELOG.md) for release history and
[AGENTS.md](AGENTS.md) for engineering notes.

---

## Roadmap

| Version | Scope | Status |
| :--- | :--- | :--- |
| 0.1.0 | Setup in the Home Assistant UI, pantry sensors, a to-do list per shopping list, diagnostics | Done (2026-12-13) |
| 0.1.1 | Brand icon, days of food and water as plain numbers | Done (2026-12-13) |
| 0.1.2 | Correct minimum Home Assistant version (2025.12), one unreadable shopping list no longer affects the sensors, lists refresh after a partial delete | Done (2026-12-24) |
| Next | GitHub releases, so the store tracks versions instead of commits | Not started |

New sensors depend on what Pantry Compass offers, so larger additions
start in that project.

---

## License

MIT. See [LICENSE](LICENSE).

---

<div align="center">

**Pantry Compass for Home Assistant**

*Inventory. Intelligence. Preparedness.*

![Home Assistant](https://img.shields.io/badge/Made%20for-Home%20Assistant-18BCF2?style=flat-square&logo=homeassistant&logoColor=white)
![Local](https://img.shields.io/badge/Local-Polling-475569?style=flat-square)
![Development](https://img.shields.io/badge/Development-Ongoing-success?style=flat-square)

</div>
