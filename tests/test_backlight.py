"""One shared backlight for all buttons: manual on/off plus an inverted pulse
on every button press, in both attached and decoupled relay modes."""

from typing import Iterator

import pytest

from tests.client import StubProc
from tests.conftest import Device
from tests.zcl_consts import (
    ZCL_ATTR_ONOFF,
    ZCL_CLUSTER_ON_OFF,
    ZCL_ONOFF_CONFIGURATION_RELAY_MODE_DETACHED,
)

CONFIG = "X;Y;SA0u;RB0;IA1;"
SWITCH_EP = 1
RELAY_EP = 2
BUTTON = "A0"
LED = "A1"
PULSE_MS = 50


@pytest.fixture()
def backlight_device() -> Iterator[Device]:
    with StubProc(device_config=CONFIG) as proc:
        yield Device(proc)


def led(device: Device) -> bool:
    return device.get_gpio(LED, refresh=True)


def test_manual_control(backlight_device: Device) -> None:
    device = backlight_device
    assert not led(device)

    device.zcl_backlight_set(SWITCH_EP, 1)
    assert device.zcl_backlight_get(SWITCH_EP) == "1"
    assert led(device)

    device.zcl_backlight_set(SWITCH_EP, 0)
    assert device.zcl_backlight_get(SWITCH_EP) == "0"
    assert not led(device)


def test_press_inverts_manual_on_then_restores(backlight_device: Device) -> None:
    device = backlight_device
    device.zcl_backlight_set(SWITCH_EP, 1)

    device.press_button(BUTTON)
    assert not led(device)  # inverted while the pulse is active

    device.step_time(PULSE_MS + 10)
    assert led(device)
    assert device.zcl_backlight_get(SWITCH_EP) == "1"


def test_press_inverts_manual_off_then_restores(backlight_device: Device) -> None:
    device = backlight_device
    device.zcl_backlight_set(SWITCH_EP, 0)

    device.press_button(BUTTON)
    assert led(device)

    device.step_time(PULSE_MS + 10)
    assert not led(device)
    assert device.zcl_backlight_get(SWITCH_EP) == "0"


def test_pulse_does_not_change_relay(backlight_device: Device) -> None:
    device = backlight_device
    device.zcl_backlight_set(SWITCH_EP, 0)
    device.zcl_switch_relay_mode_set(
        SWITCH_EP, ZCL_ONOFF_CONFIGURATION_RELAY_MODE_DETACHED
    )

    device.press_button(BUTTON)
    assert led(device)
    device.step_time(PULSE_MS + 10)

    assert not led(device)
    assert device.read_zigbee_attr(RELAY_EP, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_ONOFF) == "0"


def test_press_blinks_while_relay_attached(backlight_device: Device) -> None:
    device = backlight_device
    device.zcl_backlight_set(SWITCH_EP, 1)

    device.press_button(BUTTON)
    assert not led(device)
    assert device.read_zigbee_attr(RELAY_EP, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_ONOFF) == "1"

    device.step_time(PULSE_MS + 10)
    assert led(device)


def test_repeated_presses_do_not_stack(backlight_device: Device) -> None:
    device = backlight_device
    device.zcl_backlight_set(SWITCH_EP, 0)

    device.press_button(BUTTON)
    device.press_button(BUTTON)
    device.step_time(PULSE_MS + 10)

    assert not led(device)
    assert device.zcl_backlight_get(SWITCH_EP) == "0"


def test_manual_state_survives_reboot() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        device.zcl_backlight_set(SWITCH_EP, 1)

    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        assert device.zcl_backlight_get(SWITCH_EP) == "1"
        assert led(device)
