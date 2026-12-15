from PyViCare.PyViCareDevice import ZigbeeBatteryDevice
from PyViCare.PyViCareUtils import handleNotSupported


class RoomSensor(ZigbeeBatteryDevice):

    def getSerial(self) -> str:
        return self.accessor.device_id

    @handleNotSupported
    def getTemperature(self) -> float:
        return float(self.getProperty("device.sensors.temperature")["properties"]["value"]["value"])

    @handleNotSupported
    def getHumidity(self) -> float:
        return float(self.getProperty("device.sensors.humidity")["properties"]["value"]["value"])
