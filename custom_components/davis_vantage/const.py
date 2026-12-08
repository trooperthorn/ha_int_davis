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
"""Constants for the Davis Vantage integration."""

NAME = "Davis Vantage"
DOMAIN = "davis_vantage"
MANUFACTURER = "Davis"

DEFAULT_SYNC_INTERVAL = 30  # seconds
DEFAULT_NAME = NAME

RAIN_COLLECTOR_IMPERIAL = '0.01"'
RAIN_COLLECTOR_METRIC = '0.2 mm'
RAIN_COLLECTOR_METRIC_0_1 = '0.1 mm'

PROTOCOL_SERIAL = 'Serial'

SERVICE_SET_DAVIS_TIME = 'set_davis_time'
SERVICE_GET_DAVIS_TIME = 'get_davis_time'
SERVICE_GET_RAW_DATA = 'get_raw_data'
SERVICE_GET_INFO = 'get_info'
SERVICE_SET_YEARLY_RAIN = 'set_yearly_rain'
SERVICE_SET_ARCHIVE_PERIOD = 'set_archive_period'
SERVICE_SET_RAIN_COLLECTOR = 'set_rain_collector'
SERVICE_SET_BAROMETER_CALIBRATION = 'set_barometer_calibration'
SERVICE_GET_EEPROM = 'get_eeprom'
SERVICE_SET_EEPROM = 'set_eeprom'
SERVICE_SET_CONSOLE_LAMPS = 'set_console_lamps'
SERVICE_CLEAR_ALARMS = 'clear_alarms'
SERVICE_RUN_TEST = 'run_test'
SERVICE_GET_STATION_TYPE = 'get_station_type'
SERVICE_RXTEST = 'rxtest'
SERVICE_GET_RECEIVERS = 'get_receivers'
SERVICE_GET_CALIBRATED_VALUES = 'get_calibrated_values'
SERVICE_SET_CALIBRATED_VALUES = 'set_calibrated_values'
SERVICE_SET_YEARLY_ET = 'set_yearly_et'

MODEL_VANTAGE_PRO2 = 'Vantage Pro2'
MODEL_VANTAGE_PRO2PLUS = 'Vantage Pro2 Plus'
MODEL_VANTAGE_VUE = 'Vantage Vue'

CONFIG_STATION_MODEL = "station_model"
CONFIG_INTERVAL = "interval"
CONFIG_MINIMAL_INTERVAL = 5
CONFIG_PROTOCOL = "protocol"
CONFIG_LINK = "link"
CONFIG_PERSISTENT_CONNECTION = "persistent_connection"
CONF_USE_LOOP2 = "use_loop2"
CONFIG_IDENTITY = "identity"
CONFIG_IDENTITY_SOURCE = "identity_source"
CONFIG_IDENTITY_STRENGTH = "identity_strength"
CONFIG_LOOP2_SUPPORTED = "loop2_supported"

IDENTITY_STRONG = "strong"
IDENTITY_WEAK = "weak"

CONNECTION_DISCONNECTED = "disconnected"
CONNECTION_CONNECTING = "connecting"
CONNECTION_CONNECTED = "connected"
CONNECTION_DEGRADED = "degraded"
CONNECTION_RECONNECTING = "reconnecting"
CONNECTION_STOPPING = "stopping"
CONNECTION_CLOSED = "closed"

CONFIG_BAUD_RATE = "baud_rate"
DEFAULT_BAUD_RATE = 19200
# Valid console baud rates, fastest first, per the Davis serial protocol.
SUPPORTED_BAUD_RATES = [19200, 14400, 9600, 4800, 2400, 1200]

DEFAULT_IO_TIMEOUT = 15
DEFAULT_SHUTDOWN_TIMEOUT = 30
