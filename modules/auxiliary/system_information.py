import platform
import getpass
import socket
import os
import sys

MODULE_INFO = {
    "name": "system_information",
    "description": "Displays basic local system information."
}


def run(args=None):
    print("\nCYBERCRATE SYSTEM INFORMATION")
    print("=" * 45)

    information = {
        "Operating System": platform.system(),
        "OS Version": platform.version(),
        "Architecture": platform.machine(),
        "Processor": platform.processor() or "Not reported",
        "CPU Logical Cores": os.cpu_count(),
        "Python Version": sys.version.split()[0],
        "Hostname": socket.gethostname(),
        "Current Account": getpass.getuser()
    }

    for label, value in information.items():
        print(f"{label:<22}: {value}")

    print("=" * 45)


if __name__ == "__main__":
    run()
