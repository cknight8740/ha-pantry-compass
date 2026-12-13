# Pantry Compass for Home Assistant

A Home Assistant custom integration for [Pantry Compass](https://github.com/cknight8740/pantry-compass), a self-hosted household food inventory. It adds pantry sensors and turns each shopping list into a Home Assistant to-do list.

## What you get

| Entity | What it shows |
|---|---|
| `sensor.pantry_compass_expired_items` | Open batches past their date. The `items` attribute lists up to 20 (name, location, date). |
| `sensor.pantry_compass_expiring_soon` | Batches expiring within your "expiring soon" window (`expiring_until` attribute). |
| `sensor.pantry_compass_below_minimum` | Products under their minimum, plus status-tracked products marked low or out. |
| `sensor.pantry_compass_unknown_expiry` | Batches with no date (disabled by default). |
| `sensor.pantry_compass_days_of_food` / `_days_of_water` | Preparedness estimate (shelf-stable stock, expired excluded). Unknown until household members are set up in Pantry Compass. |
| `sensor.pantry_compass_shopping_items_open` | Unticked items across active shopping lists. |
| `sensor.pantry_compass_notifications` | Active in-app notifications. |
| `sensor.pantry_compass_last_backup` | Time of the newest backup (diagnostic). |
| `binary_sensor.pantry_compass_backup_overdue` | On when there is no backup in the last 36 hours (diagnostic). |
| `todo.pantry_compass_<list>` | One per active shopping list. Add, rename, tick, untick and delete items. Ticking is the same as ticking in the app; turning ticked items into a purchase stays in the app. |

Data is polled every 5 minutes by default (change it under the integration's **Configure**). Changes made from Home Assistant refresh straight away.

## Requirements

- Pantry Compass with API tokens (the release after PR #26, schema migration `accounts.0003_api_token`).
- Home Assistant 2025.2 or later (2026.3 or later to show the integration's icon).
- Network access from Home Assistant to Pantry Compass. With the recommended setup (Pantry Compass behind `tailscale serve`), install the **Tailscale** add-on on Home Assistant OS so it joins your tailnet, then use the `https://<host>.<tailnet>.ts.net` address.

## Install

1. In HACS, open the menu, choose **Custom repositories**, add `https://github.com/cknight8740/ha-pantry-compass` with type **Integration**, then download **Pantry Compass** and restart Home Assistant.
   Manual alternative: copy `custom_components/pantry_compass` into your Home Assistant `config/custom_components/` folder and restart.
2. In Pantry Compass, sign in as an owner, open **Users > API tokens**, create a token named "Home Assistant" with the **read** and **shopping** scopes, and copy it (it is shown once).
3. In Home Assistant, **Settings > Devices & services > Add integration > Pantry Compass**. Enter the URL and the token.

Leave out the **shopping** scope if you only want the sensors; no to-do lists are created then. If the token is revoked, Home Assistant asks for a new one.

## Security notes

- The token is stored in Home Assistant's config entry storage, like other integration credentials. Diagnostics downloads redact it and the URL.
- A token can read the summary and change shopping lists only; every other Pantry Compass endpoint refuses it. Changes are recorded in Pantry Compass as made by the owner who created the token.

## Development

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
ruff check . && ruff format --check . && pytest
```

CI runs hassfest, the HACS validation action and the tests.

## License

MIT
