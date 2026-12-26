# Changelog

## [Unreleased]

## [0.1.3] - 2026-12-26

### Removed
- The Days of food and Days of water sensors. Pantry Compass 0.8.0 no longer sends these values, so both failed to load. After updating, Home Assistant may still list the two old entities as no longer provided; open each one's settings and delete it.

### Changed
- README: the installation steps can be followed literally, with the current Marketplace, HACS and Pantry Compass screens.
- The setup window names the place where Pantry Compass makes tokens now.
- README: added a roadmap and corrected the version badge.

## [0.1.2] - 2026-12-24

### Fixed
- The minimum Home Assistant version is 2025.12, not 2025.2. The integration uses Home Assistant features that older versions don't have, so it failed to load or show shopping lists there.
- One shopping list that can't be read no longer makes every sensor unavailable. Only that list's to-do entity becomes unavailable, and it keeps its name.
- When deleting several to-do items fails partway, the list refreshes and no longer shows items that are already gone.

### Changed
- README restyled to match the other project READMEs; adds the tailnet and MagicDNS setup (`ha dns options --servers dns://100.100.100.100`), the 2026.11 Marketplace install and an update path that does not depend on the store.

## [0.1.1] - 2026-12-13

### Changed
- Days of food and Days of water are plain numbers in days with one decimal (for example "0.3 days") instead of durations ("0d 7h"). Long-term statistics for these two sensors restart under the new unit; Home Assistant may offer to fix the old statistics under Developer tools > Statistics.

### Added
- Brand icon (`brand/icon.png`, `icon@2x.png`) from the Pantry Compass app icon. Shown on Home Assistant 2026.3 and later, which read brand images from the integration folder.

## [0.1.0] - 2026-12-13

### Added
- Config flow (URL, API token, certificate check), re-authentication when the token is rejected, and an option for the update interval.
- Sensors: expired, expiring soon, below minimum, unknown expiry, days of food, days of water, open shopping items, notifications, last backup; binary sensor for an overdue backup.
- A to-do list per active shopping list: add, rename, tick, untick, add a note, delete.
- Diagnostics with the token and URL redacted.

### Fixed
- hassfest: no URL in the setup form's help text.
