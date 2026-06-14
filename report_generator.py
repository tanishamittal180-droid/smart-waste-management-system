from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet

import sqlite3
import pandas as pd
import os

os.makedirs("reports", exist_ok=True)

DB_PATH = "data/waste.db"


def create_report():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql(
        "SELECT * FROM waste_data ORDER BY id DESC LIMIT 50",
        conn
    )

    conn.close()

    pdf = SimpleDocTemplate(
        "reports/waste_report.pdf"
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "Smart Waste Monitoring Report",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 20))

    for _, row in df.iterrows():

        txt = (
            f"Time: {row['timestamp']}<br/>"
            f"Bin: {row['bin_id']}<br/>"
            f"Fill: {row['fill_percentage']}%<br/>"
            f"Status: {row['status']}<br/>"
            f"Alert: {row['alert']}<br/><br/>"
        )

        elements.append(
            Paragraph(
                txt,
                styles["BodyText"]
            )
        )

    pdf.build(elements)