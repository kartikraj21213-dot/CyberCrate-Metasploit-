"""CyberCrate Windows Event Log Analyzer."""

import platform
import subprocess


MODULE_INFO = {
    "name": "windows_event_log_analyzer",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Analyzes recent Windows System and Application event logs.",
    "tags": ["windows", "event-logs", "analysis", "defensive"]
}


def run(args=None):
    print("\n===== CYBERCRATE WINDOWS EVENT LOG ANALYZER =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    logs = ["System", "Application"]

    for log_name in logs:
        print(f"\n===== {log_name.upper()} EVENTS =====")

        command = [
            "powershell.exe",
            "-NoProfile",
            "-Command",
            (
                f"Get-WinEvent -FilterHashtable "
                f"@{{LogName='{log_name}'; Level=1,2,3}} "
                f"-MaxEvents 15 -ErrorAction SilentlyContinue | "
                "Select-Object -Property "
                "TimeCreated, Id, ProviderName, LevelDisplayName, "
                "@{Name='Message';Expression={"
                "if ($_.Message) { "
                "$_.Message.Substring(0, [Math]::Min(180, $_.Message.Length)) "
                "} else { 'No message available' }"
                "}} | Format-List"
            )
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=25,
                check=False
            )

            if result.stdout.strip():
                print(result.stdout)
            elif result.stderr.strip():
                print(f"Log information unavailable: {result.stderr.strip()}")
            else:
                print("No matching recent events found.")

        except subprocess.TimeoutExpired:
            print("Event log query timed out.")
        except OSError as error:
            print(f"Event log query failed: {error}")

    print("\n===== EVENT LOG ANALYSIS COMPLETE =====")
    print("This module only reads Windows event logs.")
