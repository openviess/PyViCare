import unittest

from PyViCare.PyViCareGateway import Gateway
from PyViCare.PyViCareService import ViCareDeviceAccessor
from tests.ViCareServiceMock import ViCareServiceMock


class E3_TCU10_x16(unittest.TestCase):
    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "gateway")
        self.service = ViCareServiceMock('response/E3_TCU10_x16.json')
        self.device = Gateway(self.accessor, self.service)

    def test_getWifiSignalStrength(self):
        self.assertEqual(self.device.getWifiSignalStrength(), -50)
