import unittest

from PyViCare.PyViCareFloorHeating import FloorHeating, FloorHeatingChannel
from PyViCare.PyViCareService import ViCareDeviceAccessor
from tests.helper import readJson
from tests.ViCareServiceMock import ViCareServiceMock


class ZK03838MainViaHeatbox2(unittest.TestCase):
    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "0")
        self.service = ViCareServiceMock('response/zigbee_zk03838_fht_main.json')
        self.device = FloorHeating(self.accessor, self.service)

    def test_getSerial(self):
        self.assertEqual(
            self.device.getSerial(), "zigbee-################")

    def test_getName(self):
        self.assertEqual(
            self.device.getName(), "EG Fußbodenthermostat")

    def test_getActiveMode(self):
        self.assertEqual(
            self.device.getActiveMode(), "heating")

    def test_getSupplyTemperature(self):
        self.assertEqual(
            self.device.getSupplyTemperature(), 31.0)

    def test_getZigbeeParentID(self):
        self.assertEqual(
            self.device.getZigbeeParentID(), "################")

    def test_getZigbeeSignalStrength(self):
        self.assertEqual(
            self.device.getZigbeeSignalStrength(), 37)

class ZK03838ChannelViaHeatbox2(unittest.TestCase):
    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "zigbee-################-2")
        self.service = ViCareServiceMock('response/zigbee_zk03838_fht_channel.json')
        self.device = FloorHeatingChannel(self.accessor, self.service)

    def test_getSerial(self):
        self.assertEqual(
            self.device.getSerial(), "zigbee-################-2")

    def test_getSerial_without_name_feature(self):
        data = readJson('response/zigbee_zk03838_fht_channel.json')
        data["data"] = [f for f in data["data"] if f["feature"] != "device.name"]
        device = FloorHeatingChannel(self.accessor, ViCareServiceMock(None, data))
        self.assertEqual(device.getSerial(), "zigbee-################-2")

    def test_getName(self):
        self.assertEqual(
            self.device.getName(), "Zone EG Bad")

    def test_getValveState(self):
        self.assertEqual(
            self.device.getValveState(), "closed")

    def test_isValveOpen(self):
        self.assertFalse(self.device.isValveOpen())
