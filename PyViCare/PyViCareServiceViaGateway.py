import logging
from typing import Any

from PyViCare.PyViCareAbstractOAuthManager import AbstractViCareOAuthManager
from PyViCare.PyViCareService import ViCareDeviceAccessor, ViCareService, readFeature

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


def filter_features_for_device(entities: list[dict[str, Any]], device_id: str) -> list[dict[str, Any]]:
    device_segment = f"/devices/{device_id}/"
    return [e for e in entities if device_segment in e.get("uri", "")]


def features_for_accessor(entities: list[dict[str, Any]], accessor: ViCareDeviceAccessor) -> list[dict[str, Any]]:
    """Pick the features of one device out of the bulk payload.

    The features of the gateway itself, such as `gateway.wifi`, have no
    `/devices/<id>/` in their uri. They belong to the gateway device.
    """
    features = filter_features_for_device(entities, accessor.device_id)
    if accessor.is_gateway:
        features += [e for e in entities if "uri" in e and "/devices/" not in e["uri"]]
    return features


def payload_for_accessor(payload: dict[str, Any], accessor: ViCareDeviceAccessor) -> dict[str, Any]:
    """Reduce the bulk payload to what the per-device endpoint would return."""
    if "data" not in payload:
        return payload
    return {**payload, "data": features_for_accessor(payload["data"], accessor)}


class ViCareServiceViaGateway(ViCareService):
    """Service that reads all device features from the gateway-wide bulk endpoint.

    One instance can serve multiple devices on the same gateway: the bulk
    response contains features for all devices, and getProperty filters by
    accessor.device_id at read time.
    """

    def __init__(self, oauth_manager: AbstractViCareOAuthManager) -> None:
        ViCareService.__init__(self, oauth_manager, [])

    def getProperty(self, accessor: ViCareDeviceAccessor, property_name: str) -> Any:
        data = self.fetch_all_features(accessor)
        return readFeature(data["data"], property_name)

    def fetch_all_features(self, accessor: ViCareDeviceAccessor) -> Any:
        return payload_for_accessor(self._fetch_bulk(accessor), accessor)

    def _fetch_bulk(self, accessor: ViCareDeviceAccessor) -> Any:
        url = (
            f'/features/installations/{accessor.id}'
            f'/gateways/{accessor.serial}/features?includeDevicesFeatures=true'
        )
        return self.oauth_manager.get(url)
