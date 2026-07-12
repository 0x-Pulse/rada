import os

import pytest

from core.alerts import send_alert, is_configured, alert_on_severe_signals, _strip_html


@pytest.fixture(autouse=True)
def _clean_twilio_env(monkeypatch):
    for k in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER"):
        monkeypatch.delenv(k, raising=False)
    yield


def test_is_configured_false_without_env_vars():
    assert is_configured() is False


def test_is_configured_true_with_all_env_vars(monkeypatch):
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "sid")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "token")
    monkeypatch.setenv("TWILIO_FROM_NUMBER", "+15555550100")
    assert is_configured() is True


def test_send_alert_does_not_raise_when_unconfigured():
    result = send_alert("+255700000000", "hello")
    assert result["sent"] is False
    assert "not set" in result["reason"]


def test_alert_on_severe_signals_only_fires_on_red_icon():
    signals = [
        {"icon": "\U0001F534", "text": "severe one"},
        {"icon": "\U0001F7E2", "text": "fine"},
        {"icon": "\U0001F534", "text": "severe two"},
    ]
    results = alert_on_severe_signals(signals, "+255700000000")
    assert len(results) == 2


def test_alert_on_severe_signals_skips_when_no_recipient():
    signals = [{"icon": "\U0001F534", "text": "severe"}]
    results = alert_on_severe_signals(signals, None)
    assert results == []


def test_strip_html_removes_tags():
    assert _strip_html("<b>bold</b> and <i>italic</i>") == "bold and italic"
