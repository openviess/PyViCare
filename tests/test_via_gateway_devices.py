"""In viaGateway mode every device sees its own features only.

The bulk payload holds the features of all devices behind the gateway, plus
the features of the gateway itself, which have no device id in their uri.
"""
import json
import unittest
from unittest.mock import Mock

from PyViCare.PyViCare import PyViCare
from PyViCare.PyViCareGateway import Gateway
from PyViCare.PyViCareGazBoiler import GazBoiler
from PyViCare.PyViCareHeatPump import HeatPump
from PyViCare.PyViCareHybrid import Hybrid
from PyViCare.PyViCareUtils import PyViCareNotSupportedFeatureError
from tests.helper import readJson

URI = "https://api.viessmann-climatesolutions.com/iot/v2/features/installations/2323232/gateways/1234567812345678"

HEATBOX2 = "response/gatewayWithDevices/heatbox2/Vitodens-300-W-WB3D-with-TRV.json"
HEATBOX2_DEVICES = [
    ("gateway", "Heatbox2_SRC", "vitoconnect", ["type:gateway;VitoconnectOpto2/OT2"]),
    ("0", "VScotHO1_72", "heating", ["type:boiler"]),
    ("zigbee-1234567890abcdef", "Smart_Device_eTRV_generic_50", "zigbee", ["type:radiator"]),
    ("RoomControl-1", "Smart_RoomControl", "roomControl", ["type:virtual;smartRoomControl"]),
]


def feature(device_id, name):
    return {"feature": name, "uri": f"{URI}/devices/{device_id}/features/{name}", "properties": {}}


def build(devices, bulk, cache_duration):
    installations = {"data": [{"id": 2323232, "gateways": [{"serial": "1234567812345678", "devices": [
        {"id": device_id, "modelId": model, "status": "Online", "deviceType": device_type, "roles": roles}
        for device_id, model, device_type, roles in devices
    ]}]}]}
    oauth = Mock()
    oauth.get.side_effect = lambda url: installations if url.startswith("/equipment/") else bulk

    vicare = PyViCare()
    vicare.setCacheDuration(cache_duration)
    vicare.loadViaGateway()
    vicare.initWithExternalOAuth(oauth)
    return {device.device_id: device for device in vicare.devices}


class ViaGatewayDevicesTest(unittest.TestCase):

    CACHE_DURATION = 60

    def test_gateway_reads_its_own_features(self):
        gateway = build(HEATBOX2_DEVICES, readJson(HEATBOX2), self.CACHE_DURATION)["gateway"].asAutoDetectDevice()
        self.assertIsInstance(gateway, Gateway)
        self.assertEqual(gateway.getSerial(), "1234567812345678")
        self.assertEqual(gateway.getWifiSignalStrength(), -72)

    def test_gateway_features_are_not_served_to_other_devices(self):
        boiler = build(HEATBOX2_DEVICES, readJson(HEATBOX2), self.CACHE_DURATION)["0"].asGeneric()
        self.assertRaises(PyViCareNotSupportedFeatureError, boiler.getProperty, "gateway.wifi")

    def test_dump_holds_the_features_of_the_device_only(self):
        devices = build(HEATBOX2_DEVICES, readJson(HEATBOX2), self.CACHE_DURATION)
        counts = {device_id: len(json.loads(device.dump_secure())["data"]) for device_id, device in devices.items()}
        # the gateway has 2 device features and 3 without a device id
        self.assertEqual(counts, {"gateway": 5, "0": 35, "zigbee-1234567890abcdef": 16, "RoomControl-1": 37})

    def test_boiler_next_to_a_heat_pump_is_no_hybrid(self):
        devices = build([
            ("0", "E3_Vitodens_300_W", "heating", ["type:boiler", "type:E3"]),
            ("1", "E3_Vitocal_250_A", "heating", ["type:heatpump", "type:E3"]),
        ], {"data": [feature("0", "heating.burners.0"), feature("1", "heating.compressors.0")]}, self.CACHE_DURATION)
        self.assertIs(type(devices["0"].asAutoDetectDevice()), GazBoiler)
        self.assertIs(type(devices["1"].asAutoDetectDevice()), HeatPump)

    def test_one_device_with_burner_and_compressor_is_a_hybrid(self):
        devices = build([
            ("0", "E3_Vitocal_250_A", "heating", ["type:heatpump", "type:E3"]),
        ], {"data": [feature("0", "heating.burners.0"), feature("0", "heating.compressors.0")]}, self.CACHE_DURATION)
        self.assertIs(type(devices["0"].asAutoDetectDevice()), Hybrid)


class ViaGatewayDevicesUncachedTest(ViaGatewayDevicesTest):

    CACHE_DURATION = 0
