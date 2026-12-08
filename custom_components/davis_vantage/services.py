# Davis Vantage Weather, a Home Assistant integration for Davis Vantage weather stations.
#
# Derived from davis_vantage (https://github.com/MarcoGos/davis_vantage):
#   Copyright (c) 2026 MarcoGos
#   Used under the MIT License; the full notice is in
#   custom_components/davis_vantage/licenses/MIT-davis_vantage.txt.
# Modified by trooperthorn, 2026.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, version 3 of the License.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-only
"""Global services file."""

from typing import Any
from zoneinfo import ZoneInfo

import probatio
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse

from .const import (
    DOMAIN,
    RAIN_COLLECTOR_IMPERIAL,
    RAIN_COLLECTOR_METRIC,
    RAIN_COLLECTOR_METRIC_0_1,
    SERVICE_CLEAR_ALARMS,
    SERVICE_GET_CALIBRATED_VALUES,
    SERVICE_GET_DAVIS_TIME,
    SERVICE_GET_EEPROM,
    SERVICE_GET_INFO,
    SERVICE_GET_RAW_DATA,
    SERVICE_GET_RECEIVERS,
    SERVICE_GET_STATION_TYPE,
    SERVICE_RUN_TEST,
    SERVICE_RXTEST,
    SERVICE_SET_ARCHIVE_PERIOD,
    SERVICE_SET_BAROMETER_CALIBRATION,
    SERVICE_SET_CALIBRATED_VALUES,
    SERVICE_SET_CONSOLE_LAMPS,
    SERVICE_SET_DAVIS_TIME,
    SERVICE_SET_EEPROM,
    SERVICE_SET_RAIN_COLLECTOR,
    SERVICE_SET_YEARLY_ET,
    SERVICE_SET_YEARLY_RAIN,
)
from .coordinator import DataUpdateCoordinator
from .utils import convert_to_iso_datetime


def _bytes_to_hex(data: bytes) -> str:
    """Format bytes as space-separated uppercase hex (e.g. b"\\x01\\x02" -> "01 02")."""
    return " ".join(f"{byte:02X}" for byte in data)

SET_YEARLY_RAIN_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("rain_clicks"): int
    }
)

SET_ARCHIVE_PERIOD_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("archive_period"): probatio.In(
            ["1", "5", "10", "15", "30", "60", "120"]
        )
    }
)

SET_RAIN_COLLECTOR_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("rain_collector"): probatio.In(
            [
                RAIN_COLLECTOR_IMPERIAL,
                RAIN_COLLECTOR_METRIC,
                RAIN_COLLECTOR_METRIC_0_1,
            ]
        )
    }
)

SET_BAROMETER_CALIBRATION_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("elevation"): probatio.All(int, probatio.Range(min=-2000, max=15000)),
        probatio.Optional("barometer", default=0.0): probatio.All(
            probatio.Coerce(float), probatio.Any(0, probatio.Range(min=20.0, max=32.5))
        ),
    }
)

HEX_ADDRESS = probatio.Match(r"^[0-9A-Fa-f]{1,3}$")
HEX_BYTES = probatio.Match(r"^([0-9A-Fa-f]{2})+$")

SET_CONSOLE_LAMPS_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("state"): bool,
    }
)

GET_EEPROM_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("address"): HEX_ADDRESS,
        probatio.Required("size"): probatio.All(int, probatio.Range(min=1, max=256)),
    }
)

SET_EEPROM_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("address"): HEX_ADDRESS,
        probatio.Required("data"): HEX_BYTES,
    }
)

SET_CALIBRATED_VALUES_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("data"): probatio.Match(r"^([0-9A-Fa-f]{2}){43}$"),
    }
)

SET_YEARLY_ET_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Optional("entry_id"): str,
        probatio.Required("et_hundredths"): int,
    }
)


class DavisServicesSetup:
    """Class to handle Integration Services."""

    def __init__(
        self, hass: HomeAssistant, config_entry: ConfigEntry | None = None
    ) -> None:
        """Initialise services."""
        self.hass = hass
        self.config_entry = config_entry
        self.coordinator: DataUpdateCoordinator | None = (
            config_entry.runtime_data.coordinator if config_entry is not None else None
        )

        self.setup_services()

    def setup_services(self):
        """Initialise the services in Hass."""
        if self.hass.services.has_service(DOMAIN, SERVICE_SET_DAVIS_TIME):
            return
        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_DAVIS_TIME,
            self.set_davis_time
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_DAVIS_TIME,
            self.get_davis_time,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_RAW_DATA,
            self.get_raw_data,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_INFO,
            self.get_info,
            supports_response=SupportsResponse.ONLY
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_YEARLY_RAIN,
            self.set_yearly_rain,
            schema=SET_YEARLY_RAIN_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_ARCHIVE_PERIOD,
            self.set_archive_period,
            schema=SET_ARCHIVE_PERIOD_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_RAIN_COLLECTOR,
            self.set_rain_collector,
            schema=SET_RAIN_COLLECTOR_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_BAROMETER_CALIBRATION,
            self.set_barometer_calibration,
            schema=SET_BAROMETER_CALIBRATION_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_EEPROM,
            self.get_eeprom,
            schema=GET_EEPROM_SERVICE_SCHEMA,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_EEPROM,
            self.set_eeprom,
            schema=SET_EEPROM_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_CONSOLE_LAMPS,
            self.set_console_lamps,
            schema=SET_CONSOLE_LAMPS_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_CLEAR_ALARMS,
            self.clear_alarms,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_RUN_TEST,
            self.run_test,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_STATION_TYPE,
            self.get_station_type,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_RXTEST,
            self.rxtest,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_RECEIVERS,
            self.get_receivers,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_GET_CALIBRATED_VALUES,
            self.get_calibrated_values,
            supports_response=SupportsResponse.ONLY,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_CALIBRATED_VALUES,
            self.set_calibrated_values,
            schema=SET_CALIBRATED_VALUES_SERVICE_SCHEMA,
        )

        self.hass.services.async_register(
            DOMAIN,
            SERVICE_SET_YEARLY_ET,
            self.set_yearly_et,
            schema=SET_YEARLY_ET_SERVICE_SCHEMA,
        )

    def _entry_for_call(self, call: ServiceCall) -> ConfigEntry:
        """Resolve one entry instead of binding services to the last setup."""
        if self.config_entry is not None:
            return self.config_entry
        requested = call.data.get("entry_id")
        if requested:
            entry = self.hass.config_entries.async_get_entry(requested)
            if entry is None or entry.domain != DOMAIN:
                raise ValueError("Unknown Davis config entry")
            return entry
        entries = self.hass.config_entries.async_entries(DOMAIN)
        if len(entries) != 1:
            raise ValueError(
                "entry_id is required when more than one Davis entry is configured"
            )
        return entries[0]

    def _client_for_call(self, call: ServiceCall):
        """Return the selected entry's single transport owner."""
        return self._entry_for_call(call).runtime_data.coordinator.client

    async def set_davis_time(self, call: ServiceCall) -> None:
        """Set Davis Time service"""
        client = self._client_for_call(call)
        await client.async_set_davis_time()

    async def get_davis_time(self, call: ServiceCall) -> dict[str, Any]:
        """Get Davis Time service"""
        client = self._client_for_call(call)
        davis_time = await client.async_get_davis_time()
        if davis_time is not None:
            return {
                "davis_time": convert_to_iso_datetime(
                    davis_time, ZoneInfo(self.hass.config.time_zone)
                )
            }
        else:
            return {"error": "Couldn't get davis time, please try again later"}

    async def get_raw_data(self, call: ServiceCall) -> dict[str, Any]:
        """Get Raw Data service"""
        client = self._client_for_call(call)
        raw_data = client.get_raw_data()
        raw_data.update(client.get_raw_hilows())
        data: dict[str, Any] = {}
        for key in raw_data:
            value = raw_data[key]
            if isinstance(value, bytes):
                data[key] = _bytes_to_hex(value)
            else:
                data[key] = value
        return data

    async def get_info(self, call: ServiceCall) -> dict[str, Any]:
        """Get Info service"""
        client = self._client_for_call(call)
        info = await client.async_get_info()
        if info is not None:
            return info
        else:
            return {
                "error": "Couldn't get firmware information from Davis weather station"
            }

    async def set_yearly_rain(self, call: ServiceCall) -> None:
        """Set Yearly Rain service"""
        client = self._client_for_call(call)
        await client.async_set_yearly_rain(call.data["rain_clicks"])

    async def set_archive_period(self, call: ServiceCall) -> None:
        """Set Archive Period service"""
        client = self._client_for_call(call)
        await client.async_set_archive_period(call.data["archive_period"])
        client.clear_cached_property("archive_period")

    async def set_rain_collector(self, call: ServiceCall) -> None:
        """Set Rain Collector service"""
        client = self._client_for_call(call)
        await client.async_set_rain_collector(call.data["rain_collector"])

    async def set_barometer_calibration(self, call: ServiceCall) -> None:
        """Set Barometer Calibration service"""
        client = self._client_for_call(call)
        await client.async_set_barometer_calibration(
            call.data["elevation"], call.data.get("barometer", 0.0)
        )

    async def get_eeprom(self, call: ServiceCall) -> dict[str, Any]:
        """Get EEPROM service (advanced/diagnostic use)"""
        client = self._client_for_call(call)
        data = await client.async_get_eeprom(call.data["address"], call.data["size"])
        return {"data": data}

    async def set_eeprom(self, call: ServiceCall) -> None:
        """Set EEPROM service (advanced use)."""
        client = self._client_for_call(call)
        await client.async_set_eeprom(call.data["address"], call.data["data"])

    async def set_console_lamps(self, call: ServiceCall) -> None:
        """Set Console Lamps service"""
        client = self._client_for_call(call)
        await client.async_set_console_lamps(call.data["state"])

    async def clear_alarms(self, call: ServiceCall) -> None:
        """Clear Active Alarms service"""
        client = self._client_for_call(call)
        await client.async_clear_alarms()

    async def run_test(self, call: ServiceCall) -> dict[str, Any]:
        """Run Test service (TEST command connection sanity check)."""
        client = self._client_for_call(call)
        return {"ok": await client.async_get_test()}

    async def get_station_type(self, call: ServiceCall) -> dict[str, Any]:
        """Get Station Type service (WRD command)."""
        client = self._client_for_call(call)
        return {"station_type": await client.async_get_station_type()}

    async def rxtest(self, call: ServiceCall) -> None:
        """RX Test service: return console to main screen, clear CRC-error count."""
        client = self._client_for_call(call)
        await client.async_rxtest()

    async def get_receivers(self, call: ServiceCall) -> dict[str, Any]:
        """Get Receivers service (RECEIVERS bitmap)."""
        client = self._client_for_call(call)
        return {"receivers": await client.async_get_receivers()}

    async def get_calibrated_values(self, call: ServiceCall) -> dict[str, Any]:
        """Get Calibrated Values service (CALED)."""
        client = self._client_for_call(call)
        return {"data": await client.async_get_calibrated_values()}

    async def set_calibrated_values(self, call: ServiceCall) -> None:
        """Set Calibrated Values service (CALFIX)."""
        client = self._client_for_call(call)
        await client.async_set_calibrated_values(call.data["data"])

    async def set_yearly_et(self, call: ServiceCall) -> None:
        """Set Yearly ET service (PUTET)."""
        client = self._client_for_call(call)
        await client.async_set_yearly_et(call.data["et_hundredths"])


def async_setup_services(hass: HomeAssistant) -> None:
    """Register Davis services once for the integration domain."""
    DavisServicesSetup(hass)
