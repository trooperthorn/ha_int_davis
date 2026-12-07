"""Integration tests for DavisVantageDataUpdateCoordinator's failure/repair-issue path.

Unlike test_client.py/test_utils.py/test_sensor.py (pure logic, no hass
needed), these exercise the coordinator against a real Home Assistant
instance via pytest-homeassistant, since the behavior
under test - UpdateFailed propagation and issue_registry state - only
means something in that context.
"""
import logging
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.update_coordinator import UpdateFailed, UpdateFailedUnreachable
from pytest_homeassistant.common import MockConfigEntry

from custom_components.davis_vantage.const import DOMAIN
from custom_components.davis_vantage.coordinator import (
    CONNECTION_ISSUE_ID,
    CONNECTION_ISSUE_THRESHOLD,
    DavisVantageDataUpdateCoordinator,
)
from custom_components.davis_vantage.protocol import (
    DavisBadAckError,
    DavisBadCRCError,
    DavisBadDataError,
    DavisNoDeviceError,
)

pytestmark = pytest.mark.asyncio


def make_coordinator(hass, client):
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={}, title="Davis Vantage (test)")
    entry.add_to_hass(hass)
    coordinator = DavisVantageDataUpdateCoordinator(
        hass=hass, client=client, device_info=MagicMock(), config_entry=entry
    )
    return coordinator, entry


def make_client(**get_current_data_kwargs) -> MagicMock:
    client = MagicMock()
    client.async_get_current_data = AsyncMock(**get_current_data_kwargs)
    client.last_exception = None
    return client


async def test_successful_update_returns_data_and_resets_streak(hass):
    client = make_client(return_value={"LastError": "", "TempOut": 72})
    coordinator, _ = make_coordinator(hass, client)

    data = await coordinator._async_update_data()

    assert data["TempOut"] == 72
    assert coordinator._consecutive_failures == 0


async def test_last_error_field_raises_update_failed(hass):
    # async_get_current_data() catches its own errors and always returns a
    # dict - a set LastError must still surface as a coordinator failure,
    # not a silent "successful" update with stale data.
    client = make_client(return_value={"LastError": "console did not ACK"})
    coordinator, _ = make_coordinator(hass, client)

    with pytest.raises(UpdateFailed) as err:
        await coordinator._async_update_data()

    assert not isinstance(err.value, UpdateFailedUnreachable)
    assert coordinator._consecutive_failures == 1


async def test_client_timeout_raises_update_failed_unreachable(hass):
    client = make_client(side_effect=TimeoutError())
    coordinator, _ = make_coordinator(hass, client)

    with pytest.raises(UpdateFailedUnreachable) as err:
        await coordinator._async_update_data()

    assert isinstance(err.value.__cause__, TimeoutError)
    assert coordinator._consecutive_failures == 1


UNREACHABLE = [
    pytest.param(FileNotFoundError(2, "No such file or directory"), id="port-missing"),
    pytest.param(PermissionError(13, "Permission denied"), id="port-permission"),
    pytest.param(ConnectionRefusedError(111, "Connection refused"), id="bridge-refused"),
    pytest.param(TimeoutError("Write timeout"), id="write-timeout"),
    pytest.param(
        DavisNoDeviceError("Console did not acknowledge the wake-up byte"), id="no-wake-ack"
    ),
]

ANSWERED = [
    pytest.param(DavisBadAckError("Expected '\\x06', got '!'"), id="bad-ack"),
    pytest.param(DavisBadCRCError("Invalid CRC in LOOP1 packet"), id="bad-crc"),
    pytest.param(
        DavisBadDataError("Expected 99-byte LOOP1 packet, got 12 bytes"), id="short-frame"
    ),
    pytest.param(ValueError("time data 'garbage' does not match format"), id="unparseable"),
]


def own_records(caplog):
    """Return the records this integration's loggers wrote."""
    return [r for r in caplog.records if r.name.startswith("custom_components.davis_vantage")]


def failed_poll(client, error):
    """Make the client report a failed poll the way async_get_current_data() does."""
    client.async_get_current_data = AsyncMock(
        return_value={"LastError": f"Couldn't acquire data on serial:/dev/ttyUSB0: {error}"}
    )
    client.last_exception = error


@pytest.mark.parametrize("error", UNREACHABLE)
async def test_unreachable_console_raises_update_failed_unreachable(hass, error):
    client = make_client()
    failed_poll(client, error)
    coordinator, _ = make_coordinator(hass, client)

    with pytest.raises(UpdateFailedUnreachable) as err:
        await coordinator._async_update_data()

    assert err.value.__cause__ is error
    assert coordinator._consecutive_failures == 1


@pytest.mark.parametrize("error", ANSWERED)
async def test_console_that_answered_badly_stays_update_failed(hass, error):
    client = make_client()
    failed_poll(client, error)
    coordinator, _ = make_coordinator(hass, client)

    with pytest.raises(UpdateFailed) as err:
        await coordinator._async_update_data()

    assert not isinstance(err.value, UpdateFailedUnreachable)
    assert coordinator._consecutive_failures == 1


async def test_unreachable_console_is_logged_once_at_info(hass, caplog):
    client = make_client()
    failed_poll(client, FileNotFoundError(2, "No such file or directory"))
    coordinator, _ = make_coordinator(hass, client)

    with caplog.at_level(logging.DEBUG, logger="custom_components.davis_vantage"):
        await coordinator.async_refresh()
        await coordinator.async_refresh()

    unavailable = [r for r in own_records(caplog) if "is unavailable" in r.getMessage()]
    assert [r.levelno for r in unavailable] == [logging.INFO]
    assert not [r for r in own_records(caplog) if r.levelno >= logging.WARNING]
    assert coordinator.last_update_success is False


async def test_timeout_is_logged_once_at_info_without_a_warning(hass, caplog):
    client = make_client(side_effect=TimeoutError())
    coordinator, _ = make_coordinator(hass, client)

    with caplog.at_level(logging.DEBUG, logger="custom_components.davis_vantage"):
        await coordinator.async_refresh()

    unavailable = [r for r in own_records(caplog) if "is unavailable" in r.getMessage()]
    assert [r.levelno for r in unavailable] == [logging.INFO]
    assert not [r for r in own_records(caplog) if r.levelno >= logging.WARNING]


async def test_bad_reply_is_still_logged_at_error(hass, caplog):
    client = make_client()
    failed_poll(client, DavisBadCRCError("Invalid CRC in LOOP1 packet"))
    coordinator, _ = make_coordinator(hass, client)

    with caplog.at_level(logging.DEBUG, logger="custom_components.davis_vantage"):
        await coordinator.async_refresh()

    errors = [r for r in own_records(caplog) if r.levelno >= logging.ERROR]
    assert [r.getMessage() for r in errors] == [
        "Error fetching davis_vantage data: Couldn't acquire data on "
        "serial:/dev/ttyUSB0: Invalid CRC in LOOP1 packet"
    ]
    assert not [r for r in own_records(caplog) if "is unavailable" in r.getMessage()]


async def test_unexpected_exception_raises_update_failed(hass):
    client = make_client(side_effect=RuntimeError("serial port vanished"))
    coordinator, _ = make_coordinator(hass, client)

    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()

    assert coordinator._consecutive_failures == 1


async def test_single_failure_does_not_create_a_repair_issue(hass):
    client = make_client(return_value={"LastError": "boom"})
    coordinator, _ = make_coordinator(hass, client)

    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()

    assert ir.async_get(hass).async_get_issue(DOMAIN, CONNECTION_ISSUE_ID) is None


async def test_repair_issue_created_after_sustained_failure(hass):
    client = make_client(return_value={"LastError": "boom"})
    coordinator, _ = make_coordinator(hass, client)

    for _ in range(CONNECTION_ISSUE_THRESHOLD):
        with pytest.raises(UpdateFailed):
            await coordinator._async_update_data()

    issue = ir.async_get(hass).async_get_issue(DOMAIN, CONNECTION_ISSUE_ID)
    assert issue is not None
    assert issue.translation_key == "connection_lost"


async def test_repair_issue_cleared_on_recovery(hass):
    client = make_client(return_value={"LastError": "boom"})
    coordinator, _ = make_coordinator(hass, client)

    for _ in range(CONNECTION_ISSUE_THRESHOLD):
        with pytest.raises(UpdateFailed):
            await coordinator._async_update_data()
    assert ir.async_get(hass).async_get_issue(DOMAIN, CONNECTION_ISSUE_ID) is not None

    client.async_get_current_data = AsyncMock(return_value={"LastError": "", "TempOut": 70})
    data = await coordinator._async_update_data()

    assert data["TempOut"] == 70
    assert ir.async_get(hass).async_get_issue(DOMAIN, CONNECTION_ISSUE_ID) is None
    assert coordinator._consecutive_failures == 0
