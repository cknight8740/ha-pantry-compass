<div align="center">

<img src="custom_components/pantry_compass/brand/icon.png" alt="Pantry Compass" width="96">

# Pantry Compass for Home Assistant

### Your pantry, on your dashboard.

![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.12%2B-18BCF2?style=for-the-badge&logo=homeassistant&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Install](https://img.shields.io/badge/Install-Marketplace%20%2F%20HACS-41BDF5?style=for-the-badge)
![IoT Class](https://img.shields.io/badge/IoT%20Class-Local%20Polling-475569?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-0.1.3-success?style=for-the-badge)

**A Home Assistant custom integration for Pantry Compass, the
self-hosted household meal planner and grocery app. It adds pantry sensors and turns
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
| Pantry Compass | 0.8.0 or later, running and opening in your browser at an `https://` address. It is a private project, so this integration is only useful to people who run it. |
| Pantry Compass sign-in | The owner account. Only an owner can make the token in step 2. |
| Home Assistant | 2025.12 or later, with an administrator account. The integration icon shows on 2026.3 or later. |
| Network | Home Assistant must reach Pantry Compass. If its address ends in `.ts.net`, do step 1 first. |

---

## Install

### Step 1 — Put Home Assistant on Your Tailnet

Only needed when your Pantry Compass address ends in `.ts.net`, and only
possible on Home Assistant OS, which has apps (formerly add-ons).

1. In Home Assistant, open **Settings > Apps**, find **Tailscale** in the
   app store, select **Install**, then **Start**.
2. Select **Open Web UI** and sign in with the Tailscale account that
   Pantry Compass is on. Use Chrome on a computer; this page doesn't work
   in every browser.
3. Install and start the **Terminal & SSH** app the same way, and open
   its Web UI. Make Home Assistant look names up through Tailscale:

   ```sh
   ha dns options --servers dns://100.100.100.100
   ha dns restart
   ```

   The first line replaces any DNS servers set there before.
4. In the same terminal, check that it can reach Pantry Compass. Change
   the address to your own:

   ```sh
   curl -sS -o /dev/null -w "%{http_code}\n" https://pantry.tail1234.ts.net/health/ready
   ```

   It has to print `200`. "Could not resolve host" means part 3 did not
   work.

### Step 2 — Make a Token in Pantry Compass

1. Open Pantry Compass in your browser and sign in as the owner.
2. Open **Settings > Sign-ins and connections** and scroll to **Home
   Assistant and scripts**.
3. Leave the name **Home Assistant** and both boxes under **It may**
   ticked. Without the grocery list box you get the sensors but no to-do
   list.
4. Select **Create token**, then **Copy**. The token starts with `pc_`
   and is shown only once, so keep the page open until step 4 is done.

### Step 3 — Download the Integration

Use the part that matches your version, which is shown under
**Settings > About**.

**Home Assistant 2026.11 or later (Marketplace)**

1. Adding a link needs a free GitHub account. Open **Settings > Devices &
   services > Marketplace**, open the three-dot menu on the
   **Marketplace** entry, select **Reconfigure**, then **Continue**, and
   follow the GitHub link and code it shows.
2. Open **Settings > Marketplace**. The first time, read and accept the
   warning.
3. Select **Add from link** in the upper-right corner, paste this address
   and select **Add**. If it asks for a type, choose **Integration**.

   ```text
   https://github.com/cknight8740/ha-pantry-compass
   ```

4. Select **Pantry Compass** in the list, then **Install**, and
   **Install** again in the window that opens.
5. Restart: **Settings > System**, the power button in the upper-right
   corner, **Restart Home Assistant**.

**Home Assistant 2025.12 to 2026.10 (HACS)**

1. If **HACS** is not in the sidebar, [install it](https://www.hacs.xyz/docs/use/)
   first.
2. Open **HACS**, open the three-dot menu in the upper-right corner and
   select **Custom repositories**.
3. Paste the address above, choose the type **Integration** and select
   **Add**.
4. Search for **Pantry Compass**, open it and select **Download**, twice.
5. Restart: **Settings > System**, the power button in the upper-right
   corner, **Restart Home Assistant**.

**Without a store:** run the commands under
[Updating without the store](#updating-without-the-store). They also
work for a first install.

### Step 4 — Connect It

1. Open **Settings > Devices & services**, select **Add integration**,
   search for **Pantry Compass** and select it.
2. **URL:** the address you open Pantry Compass at, with `https://` in
   front. **API token:** the token from step 2. Leave **Verify SSL
   certificate** on.
3. Select **Submit**.

The **Pantry Compass** device now appears with its sensors, and your
grocery list appears under **To-do lists** in the sidebar.

| Message | What to do |
| :--- | :--- |
| Failed to connect | Home Assistant can't reach the address. Repeat the check at the end of step 1. |
| Invalid or revoked API token | Make a new token in step 2 and paste all of it, including `pc_`. |
| The token needs the read scope | Make a new token with both boxes ticked. |

> [!TIP]
> If the token is removed later, Home Assistant asks you to sign in
> again; paste a new token there. The entities and their history are
> kept.

---

## Updating

When the store offers an update, it appears under **Settings >
Updates**. Install it and restart Home Assistant.

> [!NOTE]
> The repository has no GitHub releases yet, so the store tracks
> commits. The Marketplace checks added repositories every 48 hours, and
> only while GitHub is connected. In HACS, open the repository's
> three-dot menu and select **Update information** to check now.

### Updating Without the Store

In the **Terminal & SSH** app, copy the latest code into place and
restart. The `grep` line shows the version you now have:

```sh
curl -sL https://github.com/cknight8740/ha-pantry-compass/archive/refs/heads/main.tar.gz | tar -xz -C /tmp
mkdir -p /config/custom_components/pantry_compass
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
| Revocable access | Tokens are revoked in Pantry Compass under **Settings > Sign-ins and connections**. |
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
| 0.1.3 | Works with Pantry Compass 0.8 and later: days of food and water removed, token steps corrected | Done (2026-12-26) |
| Next | GitHub releases, so the store tracks versions instead of commits | Not started |

New sensors depend on what Pantry Compass offers, so larger additions
start in that project.

---

## License

MIT. See [LICENSE](LICENSE).

---

<div align="center">

**Pantry Compass for Home Assistant**

*Your pantry, on your dashboard.*

![Home Assistant](https://img.shields.io/badge/Made%20for-Home%20Assistant-18BCF2?style=flat-square&logo=homeassistant&logoColor=white)
![Local](https://img.shields.io/badge/Local-Polling-475569?style=flat-square)
![Development](https://img.shields.io/badge/Development-Ongoing-success?style=flat-square)

</div>
