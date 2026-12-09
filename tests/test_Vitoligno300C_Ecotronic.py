import unittest

from PyViCare.PyViCarePelletsBoiler import PelletsBoiler
from PyViCare.PyViCareService import ViCareDeviceAccessor
from tests.ViCareServiceMock import ViCareServiceMock


class Vitoligno300CEcotronic(unittest.TestCase):
    """Vitoligno 300-C 48 kW with Ecotronic control, suction system with switch unit and solar."""

    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "0")
        self.service = ViCareServiceMock('response/Vitoligno300C_Ecotronic.json')
        self.device = PelletsBoiler(self.accessor, self.service)

    def test_getBoilerState(self):
        self.assertEqual(self.device.getBoilerState(), "trailingLoad")

    def test_getDeviceStatus(self):
        self.assertEqual(self.device.getDeviceStatus(), "boiler run-on")

    def test_getChargingScheme(self):
        self.assertEqual(self.device.getChargingScheme(), "suctionModulAndSwitch")

    def test_getSuctionModuleHours(self):
        self.assertEqual(self.device.getSuctionModuleHours(), 270)

    def test_getBoilerTemperature(self):
        self.assertEqual(self.device.getBoilerTemperature(), 78)

    def test_getBoilerTargetTemperature(self):
        self.assertEqual(self.device.getBoilerTargetTemperature(), 80)

    def test_getAirFlapsPrimaryPosition(self):
        self.assertEqual(self.device.getAirFlapsPrimaryPosition(), 17)

    def test_getAirFlapsSecondaryPosition(self):
        self.assertEqual(self.device.getAirFlapsSecondaryPosition(), 13)

    def test_getAshLevel(self):
        self.assertEqual(self.device.getAshLevel(), 5.2)

    def test_getFuelNeed(self):
        self.assertEqual(self.device.getFuelNeed(), 8502)

    def test_getBoilerCuircuitPumpCurrentLevel(self):
        self.assertEqual(self.device.getBoilerCuircuitPumpCurrentLevel(), 100)

    def test_getBufferTopTemperature(self):
        self.assertEqual(self.device.getBufferTopTemperature(), 78.7)

    def test_getBufferBottomTemperature(self):
        self.assertEqual(self.device.getBufferBottomTemperature(), 70.8)

    def test_getSolarStatus(self):
        self.assertEqual(self.device.getSolarStatus(), "collectorTooCold")

    def test_getSolarRechargeSuppression(self):
        self.assertEqual(self.device.getSolarRechargeSuppression(), False)

    def test_getSolarCollectorTemperature(self):
        self.assertEqual(self.device.getSolarCollectorTemperature(), 0.8)

    def test_getSolarPumpActive(self):
        self.assertEqual(self.device.getSolarPumpActive(), False)
