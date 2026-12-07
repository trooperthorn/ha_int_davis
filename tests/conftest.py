"""Shared pytest setup for davis_vantage tests.

test_utils.py, test_client.py, and test_sensor.py cover pure data-transform
logic (parsing, unit correction, dash-value masking, LOOP1/LOOP2 handling)
and don't need a running Home Assistant instance, just the `homeassistant`
package installed so the integration's modules import cleanly.

test_coordinator.py goes further: it exercises DavisVantageDataUpdateCoordinator
against a real `hass` instance from pytest-homeassistant, since the behavior
under test (UpdateFailed propagation, issue_registry state) only means
something in that context. The harness registers itself as a pytest plugin when
it is installed, and its `hass` fixture enables custom integrations by default,
so this file needs no fixtures of its own; see requirements_test.txt for the pin.
"""
