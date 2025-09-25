import subprocess
import threading
import traceback
from typing import List

import psutil
class CliUtil:
    def run_cmd_with_command_and_save_file(self, command: str,log_file:str):
        try:
            with open(log_file, "a", encoding="utf-8") as log_output_file:
                self.appium_process = subprocess.Popen([
                    "cmd", "/c", "start", "cmd", "/k",
                    command],
                    shell=True,
                    stdout=log_output_file,
                    stderr=subprocess.STDOUT,
                )
                # self.appium_process = subprocess.Popen(command,
                #     shell=True,
                #     stdout=log_output_file,
                #     stderr=subprocess.STDOUT,
                # )
        except Exception as e:
            if self.appium_process:
                self.appium_process.terminate()
            self.appium_process = None

    def run_cmd_with_command(self, command: list[str], timeout:int):
        return subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout
            )

    def run_terminal_in_mac(self, command: str):
        script = '''
                tell application "Terminal"
                    do script "%s"
                    activate
                end tell
            ''' % command
        subprocess.Popen(["osascript", "-e", script])

    def stop_tracked_process(self, terminal_process: subprocess.Popen):
        # Stop tracked processes
        if terminal_process:
            terminal_process.terminate()
            terminal_process.wait(timeout=5)

    def stop_all_processes_by_name(self, name: str):
        for process in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = ' '.join(process.info['cmdline'] or [])
                if name in cmdline.lower():
                    process.terminate()
            except:
                traceback.print_exc()
