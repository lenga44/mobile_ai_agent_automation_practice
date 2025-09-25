# Connect -> Store in dict -> Use for automation -> Disconnect -> Remove from dict
import asyncio
import subprocess
import platform
import traceback
from typing import Dict, Any, List, Optional

import requests
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from appium import webdriver

from constant import appium_constant, platforms_constant
from devices.models import DeviceConnectionRequest, DeviceConnectionResult, ConnectionStatus, Platform
from service import appium_service
from service.appium_service import AppiumLauncher
from utils.cli_util import CliUtil


class DeviceManager:

    def __init__(self):
        self.appium_url = appium_constant.APPIUM_URL
        self.connected_drivers: Dict[str, Any] = {}
        self.appium_process: Optional[subprocess.Popen] = None
        self.system = platform.system().lower()
        self.command = CliUtil()

    # ======================
    # DEVICE DISCOVERY
    # ======================

    async def discover_all_devices(self) ->Dict[str, List[str]]:
        """Discover all available  devices by platform"""
        if self.system == platforms_constant.WINDOWS:
            android_devices = await self.discover_android_device()
        if self.system == platforms_constant.MAC:
            ios_devices = await self.discover_ios_device()
        else:
            ios_devices = []

        return {
            "android": android_devices,
            "ios": ios_devices
        }
    async def discover_android_device(self) -> List[str]:
        """Discover connected Android devices via ADB"""
        try:
            result = self.command.run_cmd_with_command(['adb','devices'],10)

            devices = []
            lines = result.stdout.split('\n')
            print(lines)
            for line in lines:
                if line.strip() and '\tdevice' in line and not line.startswith('List'):
                    device_id = line.split('\t')[0]
                    devices.append(device_id)
            return devices;
        except:
            traceback.print_exc()
            return []

    async def discover_ios_device(self) -> List[str]:
        """Discover connected Ios devices via xcrun"""
        try:
            result = self.command.run_cmd_with_command(['xcrun','simctl','list','devices'],10)

            if result.stderr and 'unable to find utility "simctl"' in result.stderr:
                print("💡 Xcode not installed - iOS simulators unavailable")
                return []

            devices = []
            for line in result.stdout.split('\n'):
                if '(Booted)' in line:
                    if '(' in line and ')' in line:
                        uuid_part = line.split('(')[1].split(')')[0]
                        if len(uuid_part) > 10:
                            devices.append(uuid_part)

            return devices;

        except subprocess.TimeoutExpired:
            print("⚠ ios command timeout - device discovery may be slow")
            return []
        except FileNotFoundError:
            print("(¬_¬ ) Xcode not install - ios simulators unavailable")
            return []
        except Exception as e:
            print(f"ಠ_ಠ ios device discovery failed: {e}")
            return []

    async def connect_multiple_devices(self, device_ids: List[str], platform: Platform = Platform.ANDROID) -> List[DeviceConnectionResult]:
        tasks = []
        for device_id in device_ids:
            request = DeviceConnectionRequest(
                device_name=device_id,
                platform=platform
            )
            task = self.connect_device(request)
            tasks.append(task)

        results = await asyncio.gather(*tasks,return_exceptions=True)

        connection_results = []
        for result in results:
            if isinstance(result, Exception):
                connection_results.append(
                    DeviceConnectionResult(
                        status=ConnectionStatus.ERROR,
                        message=f"Connection failed: {str(result)}"
                    )
                )
            else:
                connection_results.append(result)
        return connection_results

    # ======================
    # DEVICE CONNECTION
    # ======================

    async def connect_device(self,request: DeviceConnectionRequest) -> DeviceConnectionResult:
        try:
            if request.device_name in self.connected_drivers:
                return DeviceConnectionResult(
                    status=ConnectionStatus.ERROR,
                    message=f"Device {request.device_name} already connected"
                )

            capabilities = self._create_capabilities(request)
            driver = await self._connect_to_appium(capabilities)
            self.connected_drivers[request.device_name] = driver
            return  DeviceConnectionResult(
                status=ConnectionStatus.SUCCESS,
                message=f"Connected to {request.device_name}",
                device_info={
                    "device_id": request.device_name,
                    "name": driver.capabilities.get('device_name',request.device_name),
                    "platform": request.platform.value,
                    "version": driver.capabilities.get('platformVersion','0.0')
                }
            )

        except Exception as e:
            return DeviceConnectionResult(
                status=ConnectionStatus.ERROR,
                message=f"Connection failed: {str(e)}"
            )

    async def disconnect_device(self,device_id:str) ->bool:
        try:
            driver = self.connected_drivers.get(device_id)
            if driver:
                driver.quit()
                del self.connected_drivers[device_id]
                return True
        except Exception as e:
            print(f"⚠️ Disconnect error: {e}")
            return False

    async def disconnect_all_devices(self) ->int:
        device_ids = list(self.connected_drivers.keys())
        disconnected_count = 0
        for device_id in device_ids:
            if await self.disconnect_device(device_id):
                disconnected_count +=1
        return disconnected_count

    # =========================
    # HELPER METHODS
    # =========================

    def _create_capabilities(self,request: DeviceConnectionRequest):
        if request.platform == Platform.ANDROID:
            options = UiAutomator2Options()
            options.device_name = request.device_name
            options.udid = request.device_name
            options.platform_name = "Android"
            options.automation_name = "UiAutomator2"
            options.no_reset = True
            options.app_package = request.app_package
            options.new_command_timeout = 300
            return options

        elif request.platform == Platform.IOS:
            options = XCUITestOptions()
            options.device_name = request.device_name
            options.udid = request.device_name
            options.platform_name = "iOS"
            options.automation_name = "XCUITest"
            options.no_reset = True
            return options

    async def _connect_to_appium(self,capabilities):
        drive = webdriver.Remote(self.appium_url,options = capabilities)
        return drive

    async def auto_connect_all_devices(self):
        discovered = await self.discover_all_devices()
        android_devices = discovered['android']
        ios_devices = discovered['ios']

        if not android_devices and not ios_devices:
            return {
                "total_found":0,
                "connected":0,
                "passed_devices":[],
                "failed":0,
                "connected_devices":[],
                "failed_devices":[]
            }
        all_results = []
        all_devices_info = []

        if android_devices:
            android_results = await self.connect_multiple_devices(android_devices, Platform.ANDROID)
            all_results.extend(android_results)
            for i,device_id in enumerate(android_devices):
                all_devices_info.append({"device_id":device_id, "platform":"Android", "result": android_results[i]})

        if ios_devices:
            ios_results = await self.connect_multiple_devices(ios_devices,Platform.IOS)
            all_results.extend(ios_results)
            for i, device_id in enumerate(ios_devices):
                all_devices_info.append({"device_id":device_id, "platform":"iOS", "result": ios_results[i]})

        connected_devices = []
        failed_devices = []

        for device_info in all_devices_info:
            if device_info["result"].status == ConnectionStatus.SUCCESS:
                connected_devices.append({
                    "device_id": device_info["device_id"],
                    "platform": device_info["platform"]
                })
            else:
                failed_devices.append({
                    "device_id": device_info["device_id"],
                    "platform": device_info["platform"],
                    "error": device_info["result"].message
                })

        return {
            "total_found": len(android_devices) + len(ios_devices),
            "connected": len(connected_devices),
            "passed_devices": connected_devices,
            "failed": len(failed_devices),
            "failed_devices": failed_devices
        }


