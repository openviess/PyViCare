import unittest

from PyViCare.PyViCarePelletsBoiler import PelletsBoiler
from PyViCare.PyViCareService import ViCareDeviceAccessor
from tests.ViCareServiceMock import ViCareServiceMock


class Vitoligno300C(unittest.TestCase):
    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "0")
        self.service = ViCareServiceMock('response/Vitoligno300C.json')
        self.device = PelletsBoiler(self.accessor, self.service)

    def test_getFuelCurrent(self):
        self.assertEqual(self.device.getFuelCurrent(), 963)

    def test_getFuelMinimal(self):
        self.assertEqual(self.device.getFuelMinimal(), 250)

    def test_getFuelCapacity(self):
        self.assertEqual(self.device.getFuelCapacity(), 2000)

    def test_getFuelNeed(self):
        self.assertEqual(self.device.getFuelNeed(), 4922)
