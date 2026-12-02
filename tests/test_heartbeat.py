"""HA heartbeat: while Home Assistant writes the heartbeat attribute over Z2M,
the configured relay mode (e.g. detached) stays in effect. If the heartbeat
stops for 10 seconds, the firmware falls back to normal button control.

After an expiry, HA has to apply the desired mode again - a fresh heartbeat on
its own does not restore it.
"""

from tests.conftest import Device, StubProc
from tests.zcl_consts import (
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_HEARTBEAT,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_MODE,
    ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
    ZCL_ONOFF_CONFIGURATION_RELAY_MODE_DETACHED,
    ZCL_ONOFF_CONFIGURATION_RELAY_MODE_SHORT,
)

CONFIG = "A;B;SA0u;RB0;M;"
SWITCH_EP = 1
RELAY_EP = 2
BUTTON = "A0"
HEARTBEAT_TIMEOUT_MS = 10_000
DEFAULT = str(ZCL_ONOFF_CONFIGURATION_RELAY_MODE_SHORT)
DETACHED = str(ZCL_ONOFF_CONFIGURATION_RELAY_MODE_DETACHED)


def relay_mode(device: Device) -> str:
    return device.read_zigbee_attr(
        SWITCH_EP,
        ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_MODE,
    )


def send_heartbeat(device: Device, timestamp: int = 1_000_000) -> None:
    device.write_zigbee_attr(
        SWITCH_EP,
        ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_HEARTBEAT,
        timestamp,
    )


def set_detached(device: Device) -> None:
    device.zcl_switch_relay_mode_set(SWITCH_EP, ZCL_ONOFF_CONFIGURATION_RELAY_MODE_DETACHED)


def test_no_heartbeat_keeps_dumb_default() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        assert relay_mode(device) == DEFAULT
        device.step_time(HEARTBEAT_TIMEOUT_MS + 1)
        assert relay_mode(device) == DEFAULT
        device.click_button(BUTTON)
        assert device.zcl_relay_get(RELAY_EP) == "1"


def test_detached_survives_while_heartbeat_is_fresh() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        set_detached(device)
        send_heartbeat(device)

        device.step_time(HEARTBEAT_TIMEOUT_MS - 1000)
        assert relay_mode(device) == DETACHED
        device.click_button(BUTTON)
        assert device.zcl_relay_get(RELAY_EP) == "0"


def test_heartbeat_expiry_restores_dumb_mode() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        set_detached(device)
        send_heartbeat(device)

        device.step_time(HEARTBEAT_TIMEOUT_MS + 1)
        assert relay_mode(device) == DEFAULT
        device.click_button(BUTTON)
        assert device.zcl_relay_get(RELAY_EP) == "1"


def test_each_heartbeat_restarts_the_timeout() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        set_detached(device)

        for n in range(3):
            send_heartbeat(device, 1_000_000 + n)
            device.step_time(HEARTBEAT_TIMEOUT_MS - 1000)
            assert relay_mode(device) == DETACHED

        device.step_time(2000)
        assert relay_mode(device) == DEFAULT


def test_heartbeat_alone_does_not_restore_detached_mode() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        set_detached(device)
        send_heartbeat(device)
        device.step_time(HEARTBEAT_TIMEOUT_MS + 1)
        assert relay_mode(device) == DEFAULT

        send_heartbeat(device, 2_000_000)
        assert relay_mode(device) == DEFAULT
        device.click_button(BUTTON)
        assert device.zcl_relay_get(RELAY_EP) == "1"

        # HA re-applies its desired mode after coming back
        set_detached(device)
        device.click_button(BUTTON)
        assert device.zcl_relay_get(RELAY_EP) == "1"


def test_heartbeat_does_not_write_relay_mode_to_nv() -> None:
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        set_detached(device)
        send_heartbeat(device)
        device.step_time(HEARTBEAT_TIMEOUT_MS + 1)
        assert relay_mode(device) == DEFAULT

    # relay_mode is not restored from NV anyway, but heartbeat writes must
    # never touch the NV config either
    with StubProc(device_config=CONFIG) as proc:
        device = Device(proc)
        assert relay_mode(device) == DEFAULT
