import asyncio
import sys
import traceback

from devices.device_manager import DeviceManager
from service.appium_service import AppiumLauncher


async def main():
    device_manager = DeviceManager()
    appium_service = AppiumLauncher()
    try:
        appium_server = await appium_service.start_appium_server()
        if not appium_server:
            print("Cannot start Appium server. Please start manually")
            return

        result = await device_manager.auto_connect_all_devices()
        total_found = result['total_found']
        connected_count = result['connected']
        failed_count = result['failed']
        print(f"\n=======Total devices found: {total_found}=======\n")
        if connected_count > 0:
            print(f"Connected to {connected_count} devices:")
            print(f"{result['passed_devices']} ")
            if failed_count > 0:
                print(f"\nConnected filed: {failed_count} ")
                print(f"{result['failed_devices']} ")
        else:
            print(" No devices found")
    except KeyboardInterrupt:
        print("Interrupted by user")
    except Exception as e:
        print(f"Unexpected error: {e}")
        traceback.print_exc()
        sys.exit(1)
    finally:
        await device_manager.disconnect_all_devices()
        await appium_service.stop_appium_server()

if __name__ == "__main__":
    asyncio.run(main())