from typing import List, Dict, Any

from devices.device_manager import DeviceManager
from devices.models import DeviceConnectionRequest, Platform, ConnectionStatus


class DeviceConnection:
    def __init__(self):
        self.device_manager = DeviceManager()

    async  def auto_connect_device(self) -> List[Dict[str, Any]]:
        result = await self.device_manager.auto_connect_all_devices()
        return result['connected-devices']

    async def connect_specific_devices(self,device_ids: List[str], platform: Platform = Platform.ANDROID) -> List[Dict[str, Any]]:
        connected_devices = []

        for device_id in device_ids:
            request = DeviceConnectionRequest(
                device_name=device_id,
                platform=platform
            )

        result = await self.device_manager.connected_drivers(request)

        if result.status == ConnectionStatus.SUCCESS:
            connected_devices.append({
                "device_id": device_id,
                "platform": platform.value
            })

        return connected_devices