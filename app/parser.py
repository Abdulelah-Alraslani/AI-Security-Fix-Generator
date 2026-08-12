import json


def parse_zap_report(file_path):
    """
    Parse an OWASP ZAP JSON report and return all vulnerabilities.
    """

    # Open the ZAP JSON report
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Get all detected security alerts
    alerts = data.get("site", [{}])[0].get("alerts", [])

    vulnerabilities = []

    # Extract vulnerability information
    for alert in alerts:

        instances = alert.get("instances", [])

        vulnerability = {
            "name": alert.get("name"),
            "risk": alert.get("riskdesc"),
            "description": alert.get("desc"),
            "url": instances[0].get("uri") if instances else "",
            "parameter": instances[0].get("param") if instances else ""
        }

        vulnerabilities.append(vulnerability)

    return vulnerabilities