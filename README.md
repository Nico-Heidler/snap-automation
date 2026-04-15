# Snap Restore Bot (Telegram)

> ⚠️ Nutze das nur für legitime Support-Anfragen und deine eigenen Kontodaten.

Dieser Bot nimmt einen Command an und füllt automatisch das Snapchat-Hilfsformular vor:

- `Username`
- `Email`
- `Mobile Number`
- `Chat Type = Chat with one friend`
- `Friend's Username`

## Command

```bash
/snap_restore <freund_username>
```

Zusätzlich wird auch ein normaler Text-Command erkannt:

```bash
/snap-restore <freund_username>
```

## Setup

1. Python 3.11+ installieren.
2. Abhängigkeiten installieren:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

3. `.env` aus Beispiel erstellen:

```bash
cp .env.example .env
```

4. Werte in `.env` setzen:

- `TELEGRAM_BOT_TOKEN`
- `SNAP_USERNAME`
- `SNAP_EMAIL`
- `SNAP_MOBILE_NUMBER`
- Optional `SNAP_SUBMIT_FORM=true`, wenn wirklich automatisch abgesendet werden soll.

## Start

```bash
python bot.py
```

## Hinweis zu WhatsApp

Wenn du lieber WhatsApp willst, kannst du den gleichen `fill_snap_form(...)`-Flow wiederverwenden und stattdessen einen WhatsApp-Webhook (z. B. Twilio WhatsApp Sandbox) an `snap_restore` anbinden.
