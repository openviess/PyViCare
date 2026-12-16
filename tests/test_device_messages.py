import unittest
from unittest.mock import Mock

from PyViCare.PyViCareCachedServiceViaGateway import ViCareCachedServiceViaGateway
from PyViCare.PyViCareDevice import Device
from PyViCare.PyViCareService import ViCareDeviceAccessor, ViCareService
from tests.helper import now_is, readJson
from tests.ViCareServiceMock import ViCareServiceMock


class ReportsDeviceMessagesTest(unittest.TestCase):

    def device(self, filename):
        accessor = ViCareDeviceAccessor("[id]", "[serial]", "0")
        return Device(accessor, ViCareServiceMock(filename))

    def test_error_messages(self):
        self.assertTrue(self.device('response/Vitodens100NA.json').reportsDeviceMessages())

    def test_logbook_only(self):
        # older heat pumps report a logbook instead of the raw messages
        self.assertTrue(self.device('response/Vitocal200S_AWB-M-E-AC-201.D10.json').reportsDeviceMessages())

    def test_no_messages(self):
        self.assertFalse(self.device('response/RoomControl.json').reportsDeviceMessages())


class ReportsDeviceMessagesViaGatewayTest(unittest.TestCase):

    def setUp(self):
        self.oauth = Mock()
        self.oauth.get.return_value = readJson('response/Vitodens100NA.json')
        self.service = ViCareCachedServiceViaGateway(self.oauth, 60)

    def device(self, device_id):
        return Device(ViCareDeviceAccessor("[id]", "[serial]", device_id), self.service)

    def test_reads_the_loaded_features(self):
        with now_is('2000-01-01 00:00:00'):
            self.service.fetch_all_features(self.device("0").accessor)
        self.assertTrue(self.device("0").reportsDeviceMessages())
        self.assertEqual(self.oauth.get.call_count, 1)

    def test_messages_of_another_device_on_the_gateway(self):
        # a gateway payload holds the features of every device behind it
        with now_is('2000-01-01 00:00:00'):
            self.service.fetch_all_features(self.device("0").accessor)
        self.assertFalse(self.device("1").reportsDeviceMessages())

    def test_nothing_loaded(self):
        self.assertFalse(self.device("0").reportsDeviceMessages())
        self.oauth.get.assert_not_called()

    def test_uncached_service_holds_nothing(self):
        device = Device(ViCareDeviceAccessor("[id]", "[serial]", "0"), ViCareService(self.oauth, []))
        self.assertFalse(device.reportsDeviceMessages())
        self.oauth.get.assert_not_called()
