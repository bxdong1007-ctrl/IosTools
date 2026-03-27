import subprocess
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(BASE_DIR, "tools")

def get_devices():

    exe = os.path.join(TOOLS, "idevice_id.exe")

    result = subprocess.run(
        [exe, "-l"],
        capture_output=True,
        text=True
    )

    print("stdout:", result.stdout)
    print("stderr:", result.stderr)

    devices = result.stdout.strip().splitlines()

    return devices