# Models = Data structure + Type Safety + Business
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional


class Platform(Enum):
    ANDROID = "android"
    IOS = "ios"

class ConnectionStatus(Enum):
    SUCCESS = "success"
    ERROR = "error"

@dataclass
class DeviceConnectionRequest:
    device_name: str
    platform: Platform = Platform.ANDROID
    app_package: Optional[str] = None

@dataclass
class DeviceConnectionResult:
    status: ConnectionStatus
    message: str
    device_info: Optional[Dict] = None

@dataclass
class DeviceStatus:
    device_id: str
    name: str
    platform: Platform
    is_connected: bool
