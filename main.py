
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


if __name__ == "__main__":
    test_extraction()
    
if __name__ == "__main__":

    main()