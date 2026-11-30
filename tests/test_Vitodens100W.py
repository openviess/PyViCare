import unittest

from PyViCare.PyViCareGazBoiler import GazBoiler
from PyViCare.PyViCareService import ViCareDeviceAccessor
from PyViCare.PyViCareUtils import PyViCareNotSupportedFeatureError
from tests.ViCareServiceMock import ViCareServiceMock


class Vitodens100W(unittest.TestCase):
    def setUp(self):
        self.accessor = ViCareDeviceAccessor("[id]", "[serial]", "0")
        self.service = ViCareServiceMock('response/Vitodens100W.json')
        self.device = GazBoiler(self.accessor, self.service)

    def test_getActive(self):
        self.assertEqual(self.device.burners[0].getActive(), True)

    def test_getBoilerInternalPumpActive(self):
        self.assertEqual(self.device.getBoilerInternalPumpActive(), True)

    def test_getBurnerStarts(self):
        self.assertEqual(self.device.burners[0].getStarts(), 18187)

    def test_getBurnerHours(self):
        self.assertEqual(self.device.burners[0].getHours(), 5598)

    def test_getBurnerModulation(self):
        self.assertEqual(self.device.burners[0].getModulation(), 86.9)

    def test_getGasSummaryConsumptionHeatingCurrentDay(self):
        self.assertEqual(self.device.getGasSummaryConsumptionHeatingCurrentDay(), 1.6)
        self.assertEqual(self.device.getGasSummaryConsumptionHeatingUnit(), "cubicMeter")

    def test_getGasSummaryConsumptionDomesticHotWaterCurrentMonth(self):
        self.assertEqual(self.device.getGasSummaryConsumptionDomesticHotWaterCurrentMonth(), 0.8)
        self.assertEqual(self.device.getGasSummaryConsumptionDomesticHotWaterUnit(), "cubicMeter")

    def test_getPowerSummaryConsumptionHeatingCurrentDay(self):
        self.assertEqual(self.device.getPowerSummaryConsumptionHeatingCurrentDay(), 0.1)
        self.assertEqual(self.device.getPowerSummaryConsumptionHeatingUnit(), "kilowattHour")

    def test_getPowerSummaryConsumptionDomesticHotWaterCurrentYear(self):
        self.assertEqual(self.device.getPowerSummaryConsumptionDomesticHotWaterCurrentYear(), 1.4)
        self.assertEqual(self.device.getPowerSummaryConsumptionDomesticHotWaterUnit(), "kilowattHour")

    def test_getGasSummaryConsumptionDomesticHotWaterUnit(self):
        self.assertEqual(self.device.getGasSummaryConsumptionDomesticHotWaterUnit(), "cubicMeter")

    def test_getWifiSignalStrength(self):
        self.assertEqual(self.device.getWifiSignalStrength(), -65)

    def test_getHeatProductionSummary(self):
        self.assertEqual(self.device.getHeatProductionSummaryHeatingCurrentDay(), 17)
        self.assertEqual(self.device.getHeatProductionSummaryDomesticHotWaterCurrentYear(), 163.2)
        self.assertEqual(self.device.getHeatProductionSummaryHeatingUnit(), "kilowattHour")

    def test_getDeviceStatusMessages(self):
        status = self.device.getDeviceStatusMessages()
        self.assertEqual(len(status), 2)
        self.assertEqual(status[0]["errorCode"], "S.29")
        self.assertEqual(status[0]["priority"], "status")

    def test_getLocks(self):
        self.assertFalse(self.device.getMalfunctionLockActive())
        self.assertRaises(PyViCareNotSupportedFeatureError, self.device.getExternalLockActive)

    def test_getBurnerStops_notSupported(self):
        self.assertRaises(PyViCareNotSupportedFeatureError, self.device.getBurnerStopReasons)
        self.assertRaises(PyViCareNotSupportedFeatureError, self.device.getBurnerStopsAll, "normalStop")
        self.assertRaises(PyViCareNotSupportedFeatureError, self.device.getDomesticHotWaterBurnerStopsAll, "normalStop")

    def test_getProgramStates(self):
        # Only reducedEnergySaving is reported by this device.
        circuit = self.device.circuits[0]
        self.assertFalse(circuit.getReducedEnergySavingActive())
        self.assertEqual(circuit.getReducedEnergySavingReason(), "noDemand")
        self.assertEqual(circuit.getReducedEnergySavingDemand(), "heating")
        self.assertRaises(PyViCareNotSupportedFeatureError, circuit.getSummerEcoActive)
        self.assertRaises(PyViCareNotSupportedFeatureError, circuit.getForcedLastFromScheduleActive)
