# kilifi_smp_summary-bot
# WhatsApp Export Summarizer for Telegram

Send a WhatsApp group chat `.txt` export to your Telegram bot; it replies with key topics, decisions, open questions, and action items.

This MVP processes only exports you upload. It does not read or monitor WhatsApp groups directly. The transcript is sent to OpenAI for summarization and the summary is returned to the same Telegram chat. Share exports only when appropriate for the group.

## Setup (Windows)

Requirements: Python 3.10+, a Telegram bot token from [@BotFather](https://t.me/BotFather), and an OpenAI API key.

1. Open this folder in Visual Studio Code.
2. In the VS Code terminal run:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env`; fill in `TELEGRAM_BOT_TOKEN` and `OPENAI_API_KEY`. Never commit `.env`.
4. Run `python main.py`.
5. Message the bot `/start`. Add the shown Telegram numeric ID to `ALLOWED_TELEGRAM_USER_IDS` in `.env`; restart and send `/start` again.
6. In WhatsApp, open the group and choose **More options → Export chat → Without media**. Send the resulting `.txt` to your bot.

Defaults: 3 MB and 120,000 transcript characters. Change these in `.env`.

## Privacy

The bot accepts exports only from allowlisted Telegram IDs, keeps transcript text out of local files and logs, and sets `store=False` on OpenAI Responses API requests. It supports text exports only. Keep `.env`, the bot token, and API key private.
