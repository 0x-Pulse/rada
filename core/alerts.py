"""
core/alerts.py

SMS/WhatsApp alerting for dispatchers, via Twilio.

Honest scope note: this module is real, working integration code. What it
cannot be is "already sending real messages" -- that requires a Twilio
account, a phone number (or WhatsApp Business sender) belonging to a real
business, and API credentials, none of which I can create for you. Set
the three environment variables below and it works; without them, alerts
are logged instead of sent, and the app tells the user why.

Required environment variables to actually send:
  TWILIO_ACCOUNT_SID
  TWILIO_AUTH_TOKEN
  TWILIO_FROM_NUMBER      (a Twilio number, or 'whatsapp:+14155238886' for
                            the WhatsApp sandbox during testing)

Recipients are configured per-workspace (see core/auth.py's tenant config)
rather than hardcoded, so each customer alerts their own dispatcher.
"""

from __future__ import annotations

import os
import logging

logger = logging.getLogger("rada.alerts")


def is_configured() -> bool:
    return all(
        os.environ.get(k)
        for k in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER")
    )


def send_alert(to_number: str, message: str) -> dict:
    """Sends an SMS/WhatsApp alert. Returns a result dict with 'sent': bool.

    If Twilio credentials aren't configured, logs the message instead of
    raising -- so the app can call this unconditionally and show the user
    a clear "not configured" state rather than crashing."""
    if not is_configured():
        logger.info("ALERT (not sent -- Twilio not configured): to=%s message=%s", to_number, message)
        return {
            "sent": False,
            "reason": "Twilio credentials not set (TWILIO_ACCOUNT_SID, "
                      "TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER). Alert logged instead.",
        }

    try:
        from twilio.rest import Client  # imported lazily so the app runs without twilio installed strictly required
    except ImportError:
        return {"sent": False, "reason": "twilio package not installed (pip install twilio)."}

    try:
        client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
        msg = client.messages.create(
            body=message,
            from_=os.environ["TWILIO_FROM_NUMBER"],
            to=to_number,
        )
        return {"sent": True, "sid": msg.sid}
    except Exception as e:  # Twilio raises its own exception types; broad catch is intentional at this boundary
        logger.exception("Twilio send failed")
        return {"sent": False, "reason": str(e)}


def alert_on_severe_signals(signals: list[dict], to_number: str | None) -> list[dict]:
    """Given the Signals tab's output (see core/insights.py), sends an
    alert for any signal marked severe (red icon), if a recipient number
    is configured for the workspace. Returns the list of send results."""
    if not to_number:
        return []

    results = []
    for s in signals:
        if s.get("icon") == "\U0001F534":  # red circle -- severe signals only
            plain_text = _strip_html(s["text"])
            result = send_alert(to_number, f"Rada alert: {plain_text}")
            results.append(result)
    return results


def _strip_html(text: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", text)
