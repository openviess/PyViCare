import unittest

from PyViCare.PyViCarePelletsBoiler import PelletsBoiler
from PyViCare.PyViCareService import ViCareDeviceAccessor
from tests.ViCareServiceMock import ViCareServiceMock


class Vitoligno300C2(unittest.TestCase):
    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "0")
        self.service = ViCareServiceMock('response/Vitoligno300C_2.json')
        self.device = PelletsBoiler(self.accessor, self.service)

    def test_getBoilerOperatingPhase(self):
        self.assertEqual(self.device.getBoilerOperatingPhase(), "refillIgnition")

    def test_getBoilerState(self):
        self.assertEqual(self.device.getBoilerState(), "refillIgnition")

    def test_getDeviceStatus(self):
        self.assertEqual(self.device.getDeviceStatus(), "boiler ignite, recharge")
