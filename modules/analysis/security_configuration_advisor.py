"""Educational security configuration advisor."""

MODULE_INFO = {
    "name": "security_configuration_advisor",
    "version": "1.0.0",
    "author": "CyberCrate",
    "description": "Provides educational security configuration recommendations and a defensive checklist.",
    "tags": ["security", "education", "configuration", "hardening"]
}


RECOMMENDATIONS = {
    "accounts": [
        "Use unique passwords for important accounts.",
        "Enable multifactor authentication wherever available.",
        "Use a standard account for everyday computer activities.",
        "Review account access and remove accounts you no longer need."
    ],
    "network": [
        "Keep Windows Firewall enabled.",
        "Use WPA2-AES or WPA3 for wireless networks.",
        "Avoid unknown public Wi-Fi networks for sensitive activities.",
        "Secure your router administration account."
    ],
    "updates": [
        "Keep Windows and installed applications updated.",
        "Enable automatic security updates.",
        "Remove applications you no longer use.",
        "Install software only from trusted sources."
    ],
    "protection": [
        "Keep antivirus protection enabled.",
        "Maintain regular backups of important files.",
        "Avoid opening unexpected email attachments.",
        "Review security alerts and investigate suspicious activity."
    ]
}


def run(args=None):
    print("\n===== CYBERCRATE SECURITY CONFIGURATION ADVISOR =====")

    categories = (args or [])

    if categories and categories[0].lower() in RECOMMENDATIONS:
        selected = categories[0].lower()
        selected_categories = [selected]
    else:
        selected_categories = list(RECOMMENDATIONS)

    for category in selected_categories:
        print(f"\n--- {category.upper()} ---")

        for number, recommendation in enumerate(
            RECOMMENDATIONS[category], start=1
        ):
            print(f"{number}. {recommendation}")

    print("\n===== SECURITY ADVISORY COMPLETE =====")
    print("These are general recommendations. Review your environment before making changes.")
