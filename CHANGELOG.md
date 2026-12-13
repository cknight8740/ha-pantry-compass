# Changelog

## [0.1.0] - unreleased

### Added
- Config flow (URL, API token, certificate check), re-authentication when the token is rejected, and an option for the update interval.
- Sensors: expired, expiring soon, below minimum, unknown expiry, days of food, days of water, open shopping items, notifications, last backup; binary sensor for an overdue backup.
- A to-do list per active shopping list: add, rename, tick, untick, add a note, delete.
- Diagnostics with the token and URL redacted.

### Fixed
- hassfest: no URL in the setup form's help text.
