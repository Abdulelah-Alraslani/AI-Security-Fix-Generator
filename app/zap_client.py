
import time
import requests

ZAP_API = "http://127.0.0.1:8080"
API_KEY = "zap key"


def start_spider_scan(target_url):
    """
    Start Spider Scan
    """
    response = requests.get(
        f"{ZAP_API}/JSON/spider/action/scan/",
        params={
            "apikey": API_KEY,
            "url": target_url
        }
    )

    data = response.json()

    if "scan" not in data:
        raise Exception(f"Spider Scan Error: {data}")

    print(f"Spider Scan Started (ID={data['scan']})")

    return data["scan"]


def wait_for_spider(scan_id):
    """
    Wait until Spider finishes
    """
    while True:
        response = requests.get(
            f"{ZAP_API}/JSON/spider/view/status/",
            params={
                "apikey": API_KEY,
                "scanId": scan_id
            }
        )

        status = int(response.json()["status"])

        print(f"Spider Progress: {status}%")

        if status >= 100:
            break

        time.sleep(2)


def wait_until_site_exists(target_url):
    """
    Wait until target appears inside ZAP Sites Tree
    """
    target = target_url.rstrip("/")

    for _ in range(30):
        response = requests.get(
            f"{ZAP_API}/JSON/core/view/sites/",
            params={
                "apikey": API_KEY
            }
        )

        sites = response.json().get("sites", [])

        print("Sites:", sites)

        for site in sites:
            site = site.rstrip("/")

            if target in site or site in target:
                print("Site Found.")
                return True

        time.sleep(2)

    print("Site NOT Found.")

    return False


def start_active_scan(target_url):
    """
    Start Active Scan
    """
    response = requests.get(
        f"{ZAP_API}/JSON/ascan/action/scan/",
        params={
            "apikey": API_KEY,
            "url": target_url
        }
    )

    data = response.json()

    print("Active Scan Response:", data)

    if "scan" not in data:
        return None

    return data["scan"]


def wait_for_active(scan_id):
    """
    Wait until Active Scan finishes
    """
    if scan_id is None:
        return

    while True:
        response = requests.get(
            f"{ZAP_API}/JSON/ascan/view/status/",
            params={
                "apikey": API_KEY,
                "scanId": scan_id
            }
        )

        status = int(response.json()["status"])

        print(f"Active Scan Progress: {status}%")

        if status >= 100:
            break

        time.sleep(5)


def get_alerts():
    """
    Get all alerts from ZAP
    """
    response = requests.get(
        f"{ZAP_API}/JSON/core/view/alerts/",
        params={
            "apikey": API_KEY
        }
    )

    data = response.json()

    if "alerts" not in data:
        return []

    return data["alerts"]

