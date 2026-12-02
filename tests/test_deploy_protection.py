"""
Tests for the protections added for the online version: the daily AI limit and the password screen.
Run them all with:  python -m pytest

No test calls AWS: boto3 is replaced with a fake, and the audit log uses a temporary file.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import config.settings as settings
import src.audit_log as audit_log
import src.bedrock_client as bedrock_client
from src.bedrock_client import DailyLimitError, ask_ai

APP_FILE = str(Path(__file__).parent.parent / "app.py")


class FakeBedrock:
    """Pretends to be Amazon Bedrock and counts how often it was called."""

    calls = 0

    def converse(self, **request):
        FakeBedrock.calls += 1
        return {"output": {"message": {"content": [{"text": "fake answer"}]}}, "usage": {}, "stopReason": "end_turn"}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(audit_log, "LOG_FILE", tmp_path / "audit.jsonl")
    monkeypatch.setattr(bedrock_client, "BEDROCK_GUARDRAIL_ID", "")
    monkeypatch.setattr(bedrock_client.boto3, "client", lambda *args, **kwargs: FakeBedrock())
    FakeBedrock.calls = 0


def log_calls_today(number):
    for _ in range(number):
        audit_log.log_event("ai_call", task="test")


def test_ai_works_under_the_limit(setup, monkeypatch):
    monkeypatch.setattr(bedrock_client, "MAX_AI_CALLS_PER_DAY", 3)
    log_calls_today(2)
    assert ask_ai("hello") == "fake answer"
    assert FakeBedrock.calls == 1


def test_limit_stops_before_calling_aws(setup, monkeypatch):
    monkeypatch.setattr(bedrock_client, "MAX_AI_CALLS_PER_DAY", 3)
    log_calls_today(3)
    with pytest.raises(DailyLimitError):
        ask_ai("hello")
    assert FakeBedrock.calls == 0  # AWS was never called, so nothing was charged
    assert audit_log.read_events()[0]["event"] == "daily_limit_reached"


def test_yesterdays_calls_do_not_count(setup):
    yesterday = "2000-01-01T10:00:00+00:00"
    audit_log.LOG_FILE.write_text(f'{{"time": "{yesterday}", "event": "ai_call"}}\n', encoding="utf-8")
    assert audit_log.count_today("ai_call") == 0
    audit_log.log_event("ai_call")
    assert audit_log.count_today("ai_call") == 1


def test_password_screen_hides_the_app(setup, monkeypatch):
    monkeypatch.setattr(settings, "APP_PASSWORD", "secret123")
    at = AppTest.from_file(APP_FILE, default_timeout=30).run()
    assert len(at.tabs) == 0  # The app is hidden
    at.text_input[0].set_value("wrong")
    at.button[0].click().run()
    assert any("Wrong password" in e.value for e in at.error)
    assert len(at.tabs) == 0


def test_right_password_shows_the_app(setup, monkeypatch):
    monkeypatch.setattr(settings, "APP_PASSWORD", "secret123")
    at = AppTest.from_file(APP_FILE, default_timeout=30).run()
    at.text_input[0].set_value("secret123")
    at.button[0].click().run()
    assert len(at.tabs) == 5  # Papers, Compare, Research gaps, Report, Audit log


def test_no_password_on_your_computer(setup, monkeypatch):
    monkeypatch.setattr(settings, "APP_PASSWORD", "")
    at = AppTest.from_file(APP_FILE, default_timeout=30).run()
    assert len(at.tabs) == 5
