import asyncio
import platform
import subprocess
import traceback
from typing import Optional

import requests

from constant import appium_constant, platforms_constant
from utils.cli_util import CliUtil


class AppiumLauncher:
    def __init__(self):
        self.appium_process = None
        self.terminal_process: Optional[subprocess.Popen] = None
        self.appium_url = appium_constant.APPIUM_URL
        self.system = platform.system().lower()
        self.command = CliUtil()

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
            print("Starting Appium server in new terminal...")

            if self.system == platforms_constant.WINDOWS:
                self.command.run_cmd_with_command_and_save_file(appium_constant.START_APPIUM_SERVER_CMD,'logging/appium_log.txt')

            elif self.system == platforms_constant.MAC:
                self.command.run_terminal_in_mac(appium_constant.START_APPIUM_SERVER_CMD)

            await asyncio.sleep(3)
            if await self._is_appium_running():
                print("Apium server started successfully")
                return True
            else:
                return False
        except:
            traceback.print_exc()
    async def stop_appium_server(self):
        print("\n🛑 Stopping Appium server and closing terminal...")
        self.command.stop_tracked_process(self.terminal_process)
        # Find and stop all Appium processes
        self.command.stop_all_processes_by_name('appium')
        print("✅ Appium stopped and terminal closed")
