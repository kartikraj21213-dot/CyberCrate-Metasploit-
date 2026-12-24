"""CyberCrate Windows Certificate Store Auditor."""

import json
import platform
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


MODULE_INFO = {
    "name": "windows_certificate_store_auditor",
    "version": "1.0.1",
    "author": "CyberCrate",
    "description": "Inventories selected Windows certificate stores.",
    "tags": ["windows", "certificates", "cryptography", "audit", "defensive"]
}


def parse_certificate_date(value):
    if not value:
        return None

    text = str(value)
    match = re.search(r"/Date\((-?\d+)\)/", text)

    try:
        if match:
            milliseconds = int(match.group(1))
            return datetime.fromtimestamp(
                milliseconds / 1000,
                tz=timezone.utc
            )

        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    except (ValueError, OverflowError, OSError):
        return None


def run(args=None):
    print("\n===== WINDOWS CERTIFICATE STORE AUDITOR =====")

    if platform.system() != "Windows":
        print("This module currently supports Windows only.")
        return

    command = (
        "$stores = @('Cert:\\CurrentUser\\My', "
        "'Cert:\\LocalMachine\\My', "
        "'Cert:\\LocalMachine\\Root'); "
        "$results = foreach ($store in $stores) { "
        "Get-ChildItem -Path $store -ErrorAction SilentlyContinue | "
        "Select-Object @{Name='Store';Expression={$store}}, "
        "Subject, Issuer, Thumbprint, NotBefore, NotAfter, "
        "HasPrivateKey }; "
        "@($results) | ConvertTo-Json -Depth 4 -Compress"
    )

    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=40,
            check=False
        )

        if result.returncode != 0:
            print("Certificate inventory unavailable.")
            if result.stderr.strip():
                print(result.stderr.strip())
            return

        output = result.stdout.strip()
        certificates = json.loads(output) if output else []

        if isinstance(certificates, dict):
            certificates = [certificates]

        now = datetime.now(timezone.utc)
        expired = 0
        unparsed = 0

        for certificate in certificates:
            expiry = parse_certificate_date(
                certificate.get("NotAfter")
            )

            certificate["Expired"] = (
                expiry < now if expiry is not None else None
            )

            if expiry is None:
                unparsed += 1
            elif expiry < now:
                expired += 1

            print(f"\nStore: {certificate.get('Store', 'Unknown')}")
            print(f"Subject: {certificate.get('Subject', 'Unknown')}")
            print(f"Issuer: {certificate.get('Issuer', 'Unknown')}")
            print(
                f"Expires: {expiry.isoformat() if expiry else 'Unknown'}"
            )
            print(f"Expired: {certificate['Expired']}")

        root = Path(__file__).resolve().parents[2]
        report_dir = root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "generated_at": now.isoformat(),
            "certificates_inspected": len(certificates),
            "expired_certificates": expired,
            "unparsed_expiration_dates": unparsed,
            "certificates": certificates,
            "limitations": (
                "Only selected certificate stores were inspected. "
                "Expiration alone does not establish certificate trust "
                "or whether a certificate is safe to remove."
            )
        }

        report_file = report_dir / "certificate_store_audit.json"
        report_file.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        print("\n===== CERTIFICATE AUDIT SUMMARY =====")
        print(f"Certificates inspected: {len(certificates)}")
        print(f"Expired certificates: {expired}")
        print(f"Unparsed expiration dates: {unparsed}")
        print(f"Report saved: {report_file}")

    except subprocess.TimeoutExpired:
        print("Certificate audit timed out.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Certificate audit failed: {error}")

    print("\n===== AUDIT COMPLETE =====")
    print("No certificates or private keys were modified.")
