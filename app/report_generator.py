
from datetime import datetime

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)


def create_report(filename, website, vulnerabilities):
    doc = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()
    story = []

    scan_time = datetime.now().strftime("%d/%m/%Y %H:%M")

    high = sum(1 for v in vulnerabilities if v["risk"] == "High")
    medium = sum(1 for v in vulnerabilities if v["risk"] == "Medium")
    low = sum(1 for v in vulnerabilities if v["risk"] == "Low")
    info = sum(1 for v in vulnerabilities if v["risk"] == "Informational")

    story.append(
        Paragraph(
            "<b>AI Security Scan Report</b>",
            styles["Title"],
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"<b>Target Website:</b> {website}",
            styles["Heading2"],
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "<b>Scan Summary</b>",
            styles["Heading1"],
        )
    )

    story.append(
        Paragraph(
            f"🔴 High: {high}",
            styles["BodyText"],
        )
    )

    story.append(
        Paragraph(
            f"🟠 Medium: {medium}",
            styles["BodyText"],
        )
    )

    story.append(
        Paragraph(
            f"🟡 Low: {low}",
            styles["BodyText"],
        )
    )

    story.append(
        Paragraph(
            f"🔵 Informational: {info}",
            styles["BodyText"],
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"<b>Scan Time:</b> {scan_time}",
            styles["Heading2"],
        )
    )

    story.append(
        Paragraph(
            f"<b>Total Vulnerabilities:</b> {len(vulnerabilities)}",
            styles["Heading2"],
        )
    )

    story.append(Spacer(1, 20))

    for vuln in vulnerabilities:
        risk = vuln["risk"]

        if risk == "High":
            color = "red"
        elif risk == "Medium":
            color = "orange"
        elif risk == "Low":
            color = "gold"
        else:
            color = "blue"

        story.append(
            Paragraph(
                f"<font color='{color}'><b>{vuln['alert']}</b></font>",
                styles["Heading2"],
            )
        )

        story.append(
            Paragraph(
                f"<b>Risk:</b> {vuln['risk']}",
                styles["BodyText"],
            )
        )

        story.append(
            Paragraph(
                f"<b>Confidence:</b> {vuln['confidence']}",
                styles["BodyText"],
            )
        )

        story.append(
            Paragraph(
                f"<b>Description:</b> {vuln['description']}",
                styles["BodyText"],
            )
        )

        story.append(Spacer(1, 15))

    doc.build(story)
