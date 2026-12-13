"""Constants for the Pantry Compass integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "pantry_compass"

CONF_VERIFY_SSL: Final = "verify_ssl"
CONF_SCAN_INTERVAL_MINUTES: Final = "scan_interval_minutes"

DEFAULT_SCAN_INTERVAL: Final = timedelta(minutes=5)
MIN_SCAN_INTERVAL_MINUTES: Final = 1
MAX_SCAN_INTERVAL_MINUTES: Final = 60

REQUEST_TIMEOUT_SECONDS: Final = 20
