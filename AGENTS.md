# Engineering notes

- Home Assistant custom integration `pantry_compass`, installed through HACS as a custom repository.
- The server API lives in the private `pantry-compass` repository (ADR-024 there): `GET /api/v1/integrations/ha/summary` (scope `read`) and the shopping-list endpoints (scope `shopping`). Change the client only to match that contract.
- Follow Home Assistant's current integration patterns (config entry `runtime_data`, `DataUpdateCoordinator`, translated entity names). No third-party requirements.
- Tests use `pytest-homeassistant-custom-component` with a mocked API; data is synthetic. Never commit real hostnames, tokens or household data.
- Branches `feature/...`, `fix/...`; conventional commits; merge through pull requests with CI green. Update CHANGELOG.md with each change.
