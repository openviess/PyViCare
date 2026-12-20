from PyViCare.PyViCareDevice import Device
from PyViCare.PyViCareUtils import PyViCareNotSupportedFeatureError, handleNotSupported


class Gateway(Device):

    @handleNotSupported
    def getSerial(self):
        return self.getProperty("gateway.devices")["gatewayId"]

    @handleNotSupported
    def getWifiSignalStrength(self) -> int:
        try:
            feature = self.getProperty("gateway.wifi")
        except PyViCareNotSupportedFeatureError:
            # E3 TCUs such as the TCU10_x16 report it as tcu.wifi
            feature = self.getProperty("tcu.wifi")
        return int(feature["properties"]["strength"]["value"])
