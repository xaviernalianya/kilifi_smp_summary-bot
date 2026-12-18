import json
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Border, Side
import os
import logging
from openai import OpenAI

from pathlib import Path
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# =================================
# 1. CONFIGURATION
# =================================

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    raise ValueError("Telegram token missing!")

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO
)

logger = logging.getLogger(__name__)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL")

if not OPENAI_API_KEY:
    raise ValueError("OpenAI API key is missing from .env")

if not MODEL:
    raise ValueError("OpenAI model is missing from .env")

client = OpenAI(api_key=OPENAI_API_KEY)
def extract_meter_data(chat_text):

    response = client.responses.create(
        model=MODEL,

        instructions="""
        You are a smart meter inspection data extraction assistant
        working with Kenya Power WhatsApp reports.

        Extract inspection records from the supplied messages.

        Rules:
        - Extract only information supported by the messages.
        - Never invent meter numbers or readings.
        - Preserve meter numbers as text.
        - If information is missing, use an empty string.
        - Identify anomalies such as bypass, offline,
          zero billing and non-vending.
        - Preserve the original date and time where possible.
        - Identify the reporting officer and location if available.
        - Ignore ordinary conversations unrelated to inspections.
        """,

        input=chat_text,

        text={
            "format": {
                "type": "json_schema",
                "name": "meter_inspection_records",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "records": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "meter_number": {"type": "string"},
                                    "reading": {"type": "string"},
                                    "anomaly": {"type": "string"},
                                    "date": {"type": "string"},
                                    "time": {"type": "string"},
                                    "reported_by": {"type": "string"},
                                    "location": {"type": "string"},
                                    "remarks": {"type": "string"}
                                },
                                "required": [
                                    "meter_number",
                                    "reading",
                                    "anomaly",
                                    "date",
                                    "time",
                                    "reported_by",
                                    "location",
                                    "remarks"
                                ],
                                "additionalProperties": False
                            }
                        }
                    },
                    "required": ["records"],
                    "additionalProperties": False
                }
            }
        }
    )

    return response.output_text


# =================================
# 2. START COMMAND
# =================================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        """
WELCOME TO SMART METER REPORTING BOT

I can analyse downloaded WhatsApp
group inspection reports.

Please upload a WhatsApp chat export
in .txt format.

I will read the messages and prepare
them for analysis.
        """
    )


# =================================
# 3. RECEIVE WHATSAPP FILE
# =================================

async def receive_file(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    document = update.message.document

    # Check file extension

    if not document.file_name.lower().endswith(".txt"):

        await update.message.reply_text(
            "Please upload a WhatsApp .txt file."
        )

        return

    # Check file size (5 MB maximum)

    if document.file_size and document.file_size > 5_000_000:

        await update.message.reply_text(
            "File too large. Maximum size is 5 MB."
        )

        return

    await update.message.reply_text(
        "WhatsApp chat received. Reading messages..."
    )

    try:

        telegram_file = await document.get_file()

        file_path = (
            UPLOAD_DIR /
            f"{document.file_unique_id}.txt"
        )

        await telegram_file.download_to_drive(
            custom_path=str(file_path)
        )

        # Read WhatsApp messages

        chat_text = file_path.read_text(
            encoding="utf-8-sig",
            errors="replace"
        )

        if not chat_text.strip():

            await update.message.reply_text(
                "The uploaded file is empty."
            )

            return

        # Count messages (basic preliminary count)

        message_count = len([
            line for line in chat_text.splitlines()
            if line.strip()
        ])

        # Extract smart meter inspection data using AI

        await update.message.reply_text(
            "WhatsApp file received. AI is analysing the inspection messages..."
        )

        try:

            extracted_data = extract_meter_data(chat_text)

            await update.message.reply_text(
                "AI EXTRACTION COMPLETED!\nGenerating Excel report..."
            )

            excel_path = create_excel_report(
                extracted_data,
                f"Meter_Report_{document.file_unique_id}.xlsx"
            )

            await update.message.reply_document(
                document=excel_path,
                caption="Your Smart Meter Inspection Excel Report is ready."
            )

        except Exception as exc:

            logger.exception("AI extraction failed")

            await update.message.reply_text(
                f"AI extraction failed: {type(exc).__name__}\n"
                f"{str(exc)[:1000]}"
            )

        # Confirm successful reading

        await update.message.reply_text(
            f"""
FILE RECEIVED SUCCESSFULLY!

Filename: {document.file_name}

Characters: {len(chat_text):,}

Non-empty lines: {message_count:,}

The WhatsApp chat is ready
for inspection data extraction.
            """
        )

    except Exception:

        logger.exception("File processing failed")

        await update.message.reply_text(
            "Unable to read the WhatsApp file. "
            "Check the application logs."
        )


# =================================
# 4. HELP COMMAND
# =================================

async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        """
HOW TO USE THIS BOT

1. Open your WhatsApp group.
2. Export the chat without media.
3. Save the TXT file.
4. Upload it here.

The next version will extract:
- Meter numbers
- Meter readings
- Anomalies
- Reporting officers
- Dates
- Times
        """
    )


# =================================
# 5. MAIN APPLICATION
# =================================

def main():

    application = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("help", help_command)
    )

    application.add_handler(
        MessageHandler(
            filters.Document.ALL,
            receive_file
        )
    )

    print("Smart Meter Telegram Bot is running!")

    application.run_polling()


# =================================
# 6. RUN APPLICATION
# =================================
def test_extraction():

    sample_message = """
    17/12/2026, 08:35 - John: Meter 123456789.
    Reading 00458. Meter is offline at Kilifi.

    17/12/2026, 09:15 - Mary: Meter 987654321.
    Reading 00125. Zero billing reported at Mtwapa.
    """

    result = extract_meter_data(sample_message)

    print("\nAI EXTRACTION RESULT:")
    print(result)


def create_excel_report(extracted_data, filename):

    data = json.loads(extracted_data)
    records = data["records"]

    # Group records by meter number
    meters = {}

    for record in records:

        meter = record["meter_number"].strip()

        if not meter:
            continue

        if meter not in meters:
            meters[meter] = {
                "meter_number": meter,
                "readings": set(),
                "anomalies": set(),
                "dates": set(),
                "times": set(),
                "reporters": set(),
                "locations": set(),
                "remarks": set(),
                "report_count": 0
            }

        item = meters[meter]

        item["report_count"] += 1

        for field in [
            "reading", "anomaly", "date", "time",
            "reported_by", "location", "remarks"
        ]:
            value = record.get(field, "").strip()

            if value:
                key: str = {
                    "reported_by": "reporters",
                    "location": "locations",
                    "anomaly": "anomalies",
                    "reading": "readings",
                    "date": "dates",
                    "time": "times",
                    "remarks": "remarks"
                }[field]

                item[key].add(value)

    # Create workbook
    wb = Workbook()

    ws = wb.active
    ws.title = "Meter Records"

    headers = [
        "Meter Number",
        "Reading",
        "Anomaly",
        "Timestamp",
        "Date",
        "Reported By",
        "Location",
        "Remarks",
        "Report Count",
        "Review Required"
    ]

    ws.append(headers)

    anomaly_counts = Counter()
    officer_counts = Counter()

    for meter, item in meters.items():

        anomalies = sorted(item["anomalies"])

        for anomaly in anomalies:
            anomaly_counts[anomaly] += 1

        for officer in item["reporters"]:
            officer_counts[officer] += 1

        timestamp = " | ".join(
            f"{date} {time}"
            for date in sorted(item["dates"])
            for time in sorted(item["times"])
        )

        review = (
            "YES - Multiple reports"
            if item["report_count"] > 1
            else "NO"
        )

        ws.append([
            meter,
            " | ".join(sorted(item["readings"])),
            " | ".join(anomalies),
            timestamp,
            " | ".join(sorted(item["dates"])),
            " | ".join(sorted(item["reporters"])),
            " | ".join(sorted(item["locations"])),
            " | ".join(sorted(item["remarks"])),
            item["report_count"],
            review
        ])

    # Inspection Summary sheet
    summary = wb.create_sheet("Inspection Summary")

    summary.append(["INSPECTION SUMMARY", "VALUE"])
    summary.append(["Total WhatsApp inspection records", len(records)])
    summary.append(["Unique meters inspected", len(meters)])
    summary.append([
        "Meters reported multiple times",
        sum(1 for item in meters.values()
            if item["report_count"] > 1)
    ])

    summary.append([])
    summary.append(["ANOMALY", "UNIQUE METERS"])

    for anomaly, count in anomaly_counts.most_common():
        summary.append([anomaly, count])

    # Officer Summary sheet
    officer_sheet = wb.create_sheet("Officer Summary")

    officer_sheet.append(["REPORTING OFFICER", "UNIQUE METERS REPORTED"])

    for officer, count in officer_counts.most_common():
        officer_sheet.append([officer, count])
    # =================================
    # DASHBOARD
    # =================================

    dashboard = wb.create_sheet("Dashboard", 0)

    # Dashboard title
    dashboard.merge_cells("A1:H1")
    dashboard["A1"] = "KILIFI SMART METER INSPECTION DASHBOARD"
    dashboard["A1"].font = Font(
        size=18,
        bold=True,
        color="FFFFFF"
    )
    dashboard["A1"].fill = PatternFill(
        start_color="1F4E78",
        end_color="1F4E78",
        fill_type="solid"
    )
    dashboard["A1"].alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    dashboard.row_dimensions[1].height = 35

    # KPI cards
    kpis = [
        ("A3", "TOTAL REPORTS", "B3", "='Inspection Summary'!B2"),
        ("C3", "UNIQUE METERS", "D3", "='Inspection Summary'!B3"),
        ("E3", "REPEATED METERS", "F3", "='Inspection Summary'!B4"),
    ]

    for label_cell, label, value_cell, formula in kpis:

        dashboard[label_cell] = label
        dashboard[value_cell] = formula

        dashboard[label_cell].font = Font(
            bold=True,
            color="FFFFFF"
        )

        dashboard[label_cell].fill = PatternFill(
            start_color="4472C4",
            end_color="4472C4",
            fill_type="solid"
        )

        dashboard[value_cell].font = Font(
            size=16,
            bold=True,
            color="1F1F1F"
        )

        dashboard[value_cell].fill = PatternFill(
            start_color="D9EAF7",
            end_color="D9EAF7",
            fill_type="solid"
        )

        dashboard[label_cell].alignment = Alignment(
            horizontal="center"
        )

        dashboard[value_cell].alignment = Alignment(
            horizontal="center"
        )

    # Anomaly chart
    anomaly_chart = BarChart()

    anomaly_chart.title = "Meter Anomalies"
    anomaly_chart.x_axis.title = "Anomaly"
    anomaly_chart.y_axis.title = "Number of Meters"

    anomaly_data = Reference(
        summary,
        min_col=2,
        min_row=6,
        max_row=summary.max_row
    )

    anomaly_categories = Reference(
        summary,
        min_col=1,
        min_row=7,
        max_row=summary.max_row
    )

    if summary.max_row >= 7:

        anomaly_chart.add_data(
            anomaly_data,
            titles_from_data=True
        )

        anomaly_chart.set_categories(anomaly_categories)

        anomaly_chart.height = 8
        anomaly_chart.width = 15

        dashboard.add_chart(
            anomaly_chart,
            "A6"
        )

    # Officer performance chart
    officer_chart = BarChart()

    officer_chart.title = "Reports by Officer"
    officer_chart.x_axis.title = "Reporting Officer"
    officer_chart.y_axis.title = "Unique Meters"

    if officer_sheet.max_row >= 2:

        officer_data = Reference(
            officer_sheet,
            min_col=2,
            min_row=1,
            max_row=officer_sheet.max_row
        )

        officer_categories = Reference(
            officer_sheet,
            min_col=1,
            min_row=2,
            max_row=officer_sheet.max_row
        )

        officer_chart.add_data(
            officer_data,
            titles_from_data=True
        )

        officer_chart.set_categories(officer_categories)

        officer_chart.height = 8
        officer_chart.width = 15

        dashboard.add_chart(
            officer_chart,
            "I6"
        )

    # Dashboard column widths
    for column in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
        dashboard.column_dimensions[column].width = 18

    dashboard.freeze_panes = "A3"

    # Format all worksheets
    for sheet in wb.worksheets:

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="1F4E78",
                end_color="1F4E78",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        for column in sheet.columns:

            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            column_letter = get_column_letter(column[0].column)

            sheet.column_dimensions[column_letter].width = min(
                max(max_length + 3, 15),
                45
            )

    # Save workbook
    reports_dir = Path(__file__).resolve().parent / "reports"
    reports_dir.mkdir(exist_ok=True)

    output_path = reports_dir / filename

    wb.save(output_path)

    return output_path 
if __name__ == "__main__":

    main()