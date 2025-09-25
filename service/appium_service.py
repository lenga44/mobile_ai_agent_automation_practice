import asyncio
import platform
import subprocess
import traceback

import requests

from constant import appium_constant


class AppiumLauncher:
    def __init__(self):
        self.appium_process = None
        self.terminal_process = None
        self.appium_url = appium_constant.APPIUM_URL
        self.system = platform.system().lower()

    async def _is_appium_running(self) -> bool:
        """Check if Appium server is running"""
        try:
            response = requests.get(appium_constant.APPIUM_STATUS_URL, timeout=5)
            return response.status_code == 200
        except:
            return False

    async def start_appium_server(self) ->bool:
        try:
            if await self._is_appium_running():
                print("Appium server already running")
                return True
            print("Starting Appium server...")
            self.appium_process = subprocess.Popen(
            "appium --port 4723 --allow-cors",
                shell=True,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            await asyncio.sleep(3)
            if await self._is_appium_running():
                print("Apium server started successfully")
                return True
            else:
                return False
        except:
            traceback.print_exc()
    async def stop_appium_server(self):
        try:
            if self.appium_process:
                print("Stopping Appium server...")
                self.appium_process.terminate()
                self.appium_process.wait(timeout=5)
        except:
            if self.appium_process.poll() is None:
                print("Force skill")
                self.appium_process.kill()