import logging
import os
from dataclasses import dataclass
from dotenv import load_dotenv
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

SNAP_FORM_URL = "https://help.snapchat.com/hc/en-us/requests/new?co=true&ticket_form_id=149423"

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("snap-restore-bot")


@dataclass
class SnapConfig:
    username: str
    email: str
    mobile_number: str
    submit_form: bool


class SnapRestoreError(Exception):
    pass


def load_config() -> tuple[str, SnapConfig]:
    load_dotenv()

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not bot_token:
        raise SnapRestoreError("TELEGRAM_BOT_TOKEN fehlt in den Umgebungsvariablen.")

    username = os.getenv("SNAP_USERNAME", "").strip()
    email = os.getenv("SNAP_EMAIL", "").strip()
    mobile_number = os.getenv("SNAP_MOBILE_NUMBER", "").strip()
    submit_form = os.getenv("SNAP_SUBMIT_FORM", "false").strip().lower() in {"1", "true", "yes"}

    if not username or not email or not mobile_number:
        raise SnapRestoreError(
            "SNAP_USERNAME, SNAP_EMAIL und SNAP_MOBILE_NUMBER müssen gesetzt sein."
        )

    return bot_token, SnapConfig(
        username=username,
        email=email,
        mobile_number=mobile_number,
        submit_form=submit_form,
    )


def fill_snap_form(config: SnapConfig, friend_username: str) -> str:
    """Füllt das Snapchat-Hilfsformular aus. Optional wird es auch abgeschickt."""
    if not friend_username or " " in friend_username:
        raise SnapRestoreError("Bitte einen gültigen Friend-Username ohne Leerzeichen übergeben.")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.goto(SNAP_FORM_URL, wait_until="domcontentloaded", timeout=60_000)

            page.get_by_label("Username", exact=False).first.fill(config.username)
            page.get_by_label("Email", exact=False).first.fill(config.email)
            page.get_by_label("Mobile Number", exact=False).first.fill(config.mobile_number)

            chat_type = page.get_by_label("Is this Chat with one friend or a group?", exact=False).first
            chat_type.select_option(label="Chat with one friend")

            page.get_by_label("Your friend's Snapchat username", exact=False).first.fill(friend_username)

            if config.submit_form:
                page.get_by_role("button", name="Submit").first.click()
                return f"Formular wurde für '{friend_username}' abgesendet."
            return (
                f"Formular wurde für '{friend_username}' vorausgefüllt (Dry-Run, nicht abgesendet)."
            )
        except PlaywrightTimeoutError as exc:
            raise SnapRestoreError("Timeout beim Laden/Ausfüllen des Snapchat-Formulars.") from exc
        except Exception as exc:  # noqa: BLE001
            raise SnapRestoreError(f"Fehler beim Ausfüllen des Formulars: {exc}") from exc
        finally:
            browser.close()


async def snap_restore(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(
            "Nutzung: /snap_restore <freund_username>\n"
            "Beispiel: /snap_restore max.mustermann"
        )
        return

    friend_username = context.args[0].strip()

    try:
        _, config = load_config()
        result = fill_snap_form(config, friend_username)
        await update.message.reply_text(result)
    except SnapRestoreError as exc:
        await update.message.reply_text(f"❌ {exc}")


async def handle_hyphen_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (update.message.text or "").strip()
    if not text.startswith("/snap-restore"):
        return

    parts = text.split(maxsplit=1)
    context.args = parts[1].split() if len(parts) == 2 else []
    await snap_restore(update, context)


def main() -> None:
    bot_token, _ = load_config()

    app = Application.builder().token(bot_token).build()
    app.add_handler(CommandHandler("snap_restore", snap_restore))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_hyphen_command))

    logger.info("Bot gestartet. Warte auf /snap_restore ...")
    app.run_polling()


if __name__ == "__main__":
    main()
