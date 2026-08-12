
from datetime import datetime

from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.ai_service import explain_vulnerability
from app.report_generator import create_report
from app.zap_client import (
    get_alerts,
    start_active_scan,
    start_spider_scan,
    wait_for_active,
    wait_for_spider,
    wait_until_site_exists,
)

app = FastAPI(
    title="AI Security Fix Generator",
    version="1.0.0",
)

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

latest_website = ""
latest_alerts = []


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


@app.post("/scan", response_class=HTMLResponse)
async def scan_website(
    request: Request,
    website_url: str = Form(...),
):
    global latest_website, latest_alerts

    # Spider Scan
    spider_id = start_spider_scan(website_url)
    wait_for_spider(spider_id)

    # انتظر حتى يظهر الموقع داخل ZAP
    if not wait_until_site_exists(website_url):
        return HTMLResponse("""
            <html>
                <body style="font-family:Arial;text-align:center;margin-top:80px;">
                    <h1>❌ Scan Failed</h1>
                    <p>The website was not added to the ZAP Sites Tree.</p>
                </body>
            </html>
        """)

    # Active Scan
    active_id = start_active_scan(website_url)

    if active_id is not None:
        wait_for_active(active_id)

    # Get Alerts
    alerts = get_alerts()

    latest_website = website_url

    # وقت تنفيذ الفحص
    scan_time = datetime.now().strftime("%d/%m/%Y %H:%M")

    high = 0
    medium = 0
    low = 0
    info = 0

    grouped_alerts = {}

    # تجميع الثغرات وحساب كل ثغرة فريدة مرة واحدة
    for alert in alerts:
        name = alert["alert"]

        if name not in grouped_alerts:
            grouped_alerts[name] = {
                "risk": alert["risk"],
                "confidence": alert["confidence"],
                "description": alert["description"],
                "urls": [],
            }

            risk = alert["risk"]

            if risk == "High":
                high += 1
            elif risk == "Medium":
                medium += 1
            elif risk == "Low":
                low += 1
            else:
                info += 1

        if alert["url"] not in grouped_alerts[name]["urls"]:
            grouped_alerts[name]["urls"].append(alert["url"])

    # إرسال الثغرات المجمعة فقط إلى ملف PDF
    latest_alerts = []

    for name, alert_info in grouped_alerts.items():
        latest_alerts.append(
            {
                "alert": name,
                "risk": alert_info["risk"],
                "confidence": alert_info["confidence"],
                "description": alert_info["description"],
            }
        )

    # ترتيب الثغرات حسب الخطورة
    risk_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3,
        "Informational": 4,
    }

    sorted_alerts = sorted(
        grouped_alerts.items(),
        key=lambda item: risk_order.get(item[1]["risk"], 99),
    )

    # تحديد مستوى الخطورة العام
    if high > 0:
        overall = "🔴 HIGH"
        overall_color = "#d32f2f"
    elif medium > 0:
        overall = "🟠 MEDIUM"
        overall_color = "#ef6c00"
    elif low > 0:
        overall = "🟡 LOW"
        overall_color = "#f9a825"
    else:
        overall = "🟢 SAFE"
        overall_color = "#2e7d32"

    html = f"""
    <html>
        <head>
            <title>Scan Results</title>
        </head>

       <body style="
    font-family:Poppins,Arial,sans-serif;
    margin:0;
    padding:40px;
    background:#0f172a;
">
        ">
<div style="
    max-width:1100px;
    margin:auto;
    background:white;
    color:#1e293b;
    padding:40px;
    border-radius:20px;
    box-shadow:0 15px 40px rgba(0,0,0,.12);
">
                <h1 style="
                    color:#1e3a8a;
                    font-size:42px;
                    text-align:center;
                ">
                    🛡️ Security Scan Report
                </h1>

                <h2 style="color:#555;">🎯 Target Website</h2>

                <p style="
                    font-size:22px;
                    font-weight:bold;
                    color:#1976d2;
                ">
                    {website_url}
                </p>

                <p style="
                    color:#666;
                    font-size:16px;
                    margin-top:8px;
                ">
                    📅 Scan Time: {scan_time}
                </p>

                <hr>
                <h2>Detected Vulnerabilities</h2>
    """

    if len(alerts) == 0:
        html += "<p>No vulnerabilities found.</p>"

    html += f"""
        <div style="
            display:flex;
            justify-content:center;
            gap:20px;
            margin:35px 0;
        ">
            <div style="
                background:#ffebee;
                padding:20px;
                border-radius:15px;
                width:180px;
                text-align:center;
            ">
                <h3 style="color:#d32f2f;">🔴 High</h3>
                <h1>{high}</h1>
            </div>

            <div style="
                background:#fff3e0;
                padding:20px;
                border-radius:15px;
                width:180px;
                text-align:center;
            ">
                <h3 style="color:#ef6c00;">🟠 Medium</h3>
                <h1>{medium}</h1>
            </div>

            <div style="
                background:#fffde7;
                padding:20px;
                border-radius:15px;
                width:180px;
                text-align:center;
            ">
                <h3 style="color:#f9a825;">🟡 Low</h3>
                <h1>{low}</h1>
            </div>

            <div style="
                background:#e3f2fd;
                padding:20px;
                border-radius:15px;
                width:180px;
                text-align:center;
            ">
                <h3 style="color:#1565c0;">🔵 Info</h3>
                <h1>{info}</h1>
            </div>
        </div>

        <div style="
            background:{overall_color};
            color:#1e293b;
            padding:20px;
            border-radius:15px;
            text-align:center;
            font-size:26px;
            font-weight:bold;
            margin:30px 0;
        ">
            Overall Risk Level
            <br><br>
            {overall}
        </div>

        <h3>Total Vulnerabilities: {len(grouped_alerts)}</h3>
        <br>
    """

    # عرض الثغرات المرتبة
    for name, alert_info in sorted_alerts:
        ai_result = explain_vulnerability(
            name,
            alert_info["description"],
        )

        if alert_info["risk"] == "High":
            color = "#ff4d4d"
        elif alert_info["risk"] == "Medium":
            color = "#ff9800"
        elif alert_info["risk"] == "Low":
            color = "#f1c40f"
        else:
            color = "#3498db"

        html += f"""
        <div style="
            border-left:8px solid {color};
            border:1px solid #ddd;
            border-radius:10px;
            padding:15px;
            margin-bottom:20px;
            background:#fafafa;
        ">
            <h2>{name}</h2>

            <p><b>Risk:</b> {alert_info["risk"]}</p>
            <p><b>Confidence:</b> {alert_info["confidence"]}</p>
            <p><b>Description:</b> {alert_info["description"]}</p>

            <hr>

            <h3>🤖 AI Explanation</h3>

            <pre style="
                background:#f5f5f5;
                padding:15px;
                border-radius:8px;
                white-space:pre-wrap;
            ">
{ai_result}
            </pre>
        </div>
        """

    html += """
                <div style="text-align:center; margin-top:30px;">
                    <a href="/download-report">
                        <button style="
                            background:#1976d2;
                            color:white;
                            border:none;
                            padding:15px 30px;
                            border-radius:8px;
                            font-size:18px;
                            cursor:pointer;
                        ">
                            📄 Download PDF Report
                        </button>
                    </a>
                </div>
            </div>
        </body>
    </html>
    """

    return HTMLResponse(content=html)


@app.get("/download-report")
def download_report():
    create_report(
        "Security_Report.pdf",
        latest_website,
        latest_alerts,
    )

    return FileResponse(
        "Security_Report.pdf",
        filename="Security_Report.pdf",
        media_type="application/pdf",
    )
