import pytest

from tests.client import StubProc
from tests.conftest import Device, RelayButtonPair
from tests.zcl_consts import (
    ZCL_ATTR_ONOFF,
    ZCL_ATTR_START_UP_ONOFF,
    ZCL_CLUSTER_ON_OFF,
    ZCL_CMD_ONOFF_OFF,
    ZCL_CMD_ONOFF_ON,
    ZCL_CMD_ONOFF_TOGGLE,
    ZCL_START_UP_ONOFF_SET_ONOFF_TO_OFF,
    ZCL_START_UP_ONOFF_SET_ONOFF_TO_ON,
    ZCL_START_UP_ONOFF_SET_ONOFF_TO_PREVIOUS,
    ZCL_START_UP_ONOFF_SET_ONOFF_TOGGLE,
)


@pytest.mark.parametrize(
    "cmd_id,expected",
    [
        (ZCL_CMD_ONOFF_ON, True),
        (ZCL_CMD_ONOFF_OFF, False),
    ],
)
def test_relay_onoff_toggle_commands(
    device: Device,
    relay_button_pairs: list[RelayButtonPair],
    cmd_id: int,
    expected: bool,
):
    for pair in relay_button_pairs:
        device.call_zigbee_cmd(pair.relay_endpoint, ZCL_CLUSTER_ON_OFF, cmd_id)
        assert device.read_zigbee_attr(
            pair.relay_endpoint, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_ONOFF
        ) == ("1" if expected else "0")
        assert device.get_gpio(pair.relay_pin) == expected, pair.relay_pin


def test_relay_toggle_commands(
    device: Device,
    relay_button_pairs: list[RelayButtonPair],
):
    for pair in relay_button_pairs:
        device.zcl_relay_off(pair.relay_endpoint)
        device.call_zigbee_cmd(
            pair.relay_endpoint, ZCL_CLUSTER_ON_OFF, ZCL_CMD_ONOFF_TOGGLE
        )
        assert (
            device.read_zigbee_attr(
                pair.relay_endpoint, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_ONOFF
            )
            == "1"
        )
        assert device.get_gpio(pair.relay_pin)

        device.call_zigbee_cmd(
            pair.relay_endpoint, ZCL_CLUSTER_ON_OFF, ZCL_CMD_ONOFF_TOGGLE
        )
        assert (
            device.read_zigbee_attr(
                pair.relay_endpoint, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_ONOFF
            )
            == "0"
        )
        assert not device.get_gpio(pair.relay_pin)



@pytest.mark.parametrize(
    "mode,before_state,after_state",
    [
        (ZCL_START_UP_ONOFF_SET_ONOFF_TO_OFF, False, False),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TO_OFF, True, False),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TO_ON, False, True),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TO_ON, True, True),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TOGGLE, False, True),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TOGGLE, True, False),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TO_PREVIOUS, False, False),
        (ZCL_START_UP_ONOFF_SET_ONOFF_TO_PREVIOUS, True, True),
    ],
)
def test_relay_cluster_startup_attr(
    mode: int, before_state: bool, after_state: bool
) -> None:
    """Test that writable switch cluster attributes are preserved across device restarts via NVM"""
    device_config = "A;B;RB0;"  # Two switches and two relays
    endpoint = 1

    # First session: set mode and relay state
    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        device.write_zigbee_attr(
            endpoint, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_START_UP_ONOFF, mode
        )
        if before_state:
            device.zcl_relay_on(endpoint)
        else:
            device.zcl_relay_off(endpoint)

    # Second session: restart device and check relay state
    with StubProc(device_config=device_config) as proc:
        device = Device(proc)

        assert device.zcl_relay_get(endpoint) == ("1" if after_state else "0")
        assert device.get_gpio("B0") == after_state
