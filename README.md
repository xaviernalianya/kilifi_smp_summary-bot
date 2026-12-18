# Kilifi Smart Meter Reporting Bot

An AI-powered Telegram bot that processes exported WhatsApp group conversations containing smart meter inspection reports and converts the extracted information into structured Excel reports.

The project is designed to support smart meter inspection monitoring, anomaly identification, reporting and data management.

## 1. Project Overview

The Kilifi Smart Meter Reporting Bot automates the process of extracting inspection information from WhatsApp group chat exports.

Instead of manually reviewing hundreds of WhatsApp messages, users can upload a `.txt` chat export to the Telegram bot. The bot processes the messages using the OpenAI API and generates an Excel report.

### Main Objectives

- Automate extraction of smart meter inspection information.
- Identify reported meter anomalies.
- Reduce manual data entry and reporting.
- Identify repeated meter reports.
- Organise inspection information into Excel.
- Support operational monitoring and decision-making.

## 2. Key Features

### WhatsApp Chat Processing
- Accepts WhatsApp chat exports in `.txt` format.
- Reads exported messages automatically.
- Rejects unsupported file formats.
- Checks uploaded file size.

### AI-Powered Data Extraction

Uses the OpenAI API to extract:

- Meter number
- Meter reading
- Anomaly
- Inspection date
- Inspection time
- Reporting officer
- Location
- Inspection remarks

### Excel Report Generation

Generates an Excel workbook containing:

**1. Meter Records**
- Meter number
- Readings
- Anomalies
- Inspection dates
- Reporting officers
- Locations
- Report count
- Review status

**2. Inspection Summary**
- Total inspection reports
- Unique meters inspected
- Meters reported multiple times
- Anomaly breakdown

**3. Officer Summary**
- Reporting officers
- Unique meters reported
- Total reports

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Telegram Bot API | User interaction and file uploads |
| python-telegram-bot | Telegram bot framework |
| OpenAI API | AI-powered information extraction |
| OpenPyXL | Excel workbook generation |
| python-dotenv | Environment variable management |
| JSON | Structured extraction output |

## 4. Project Structure

```text
kilifi_smp_summary-bot/
│
├── main.py
├── .env
├── .gitignore
│
├── uploads/
│   └── WhatsApp chat exports
│
├── reports/
│   └── Generated Excel reports
│
└── README.md
```

## 5. Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or later
- Visual Studio Code
- A Telegram account
- A Telegram bot token
- An OpenAI API key with available API credits

### Step 1: Clone or Download the Project

Open the project directory in Visual Studio Code.

### Step 2: Create a Virtual Environment

Run:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

Run:

```bash
pip install python-telegram-bot openai python-dotenv openpyxl requests
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Add:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_available_model
```

Replace the placeholder values with your own credentials.

**Important:** Never publish your API keys or Telegram bot token.

### Step 5: Run the Bot

Start the application:

```bash
python main.py
```

Expected terminal message:

```text
Smart Meter Telegram Bot is running!
```

## 6. How to Use the Bot

1. Open the WhatsApp smart meter inspection group.
2. Export the group conversation without media.
3. Save the exported conversation as a `.txt` file.
4. Open your Telegram bot.
5. Send `/start`.
6. Upload the WhatsApp `.txt` file.
7. Wait for AI extraction and Excel report generation.
8. Download the generated Excel workbook.

## 7. Supported Anomaly Categories

The AI extraction instructions currently identify anomalies such as:

- Offline meters
- Zero billing
- Non-vending
- Meter bypass

Other anomalies may also be extracted when clearly reported in the WhatsApp messages.

## 8. Future Development

The following features are planned:

### Excel Improvements
- Inspection History worksheet.
- Improved duplicate handling.
- Conflicting reading detection.
- Missing information validation.
- Improved timestamp handling.

### Data Visualisation
- Anomaly distribution charts.
- Officer performance summaries.
- Inspection trend analysis.
- Interactive Excel dashboard.

### Management Reporting
- Automated management summaries.
- Key inspection findings.
- Revenue recovery opportunities.
- Operational recommendations.

### GIS Integration
- Geographic mapping of inspected meters.
- Spatial distribution of anomalies.
- Location-based inspection monitoring.
- Potential ArcGIS integration.

## 9. Data Protection and Security

This application processes inspection information that may contain sensitive customer and electricity network data.

Before processing actual operational records:

- Obtain the necessary organisational approval for external API processing.
- Protect Telegram bot credentials and OpenAI API keys.
- Restrict bot access to authorised personnel before operational deployment.
- Follow Kenya Power data protection and information security policies.
- Avoid publishing customer information in public repositories.

## 10. Project Status

**Current development stage:** Working prototype.

Completed:
- Telegram bot setup.
- WhatsApp `.txt` file reception.
- WhatsApp message reading.
- OpenAI API integration.
- Structured AI extraction.
- Excel report generation.
- Basic duplicate meter grouping.

Planned:
- Improved inspection history.
- Data validation and conflict detection.
- Anomaly dashboard.
- Management reporting.
- GIS integration.

---

**Project:** Kilifi Smart Meter Reporting Bot  
**Developer:** Xavier Nalianya  
**Domain:** Geospatial Technology | Python | Artificial Intelligence | Data Analytics  
**Primary Application:** Smart Meter Inspection Reporting