
from types import SimpleNamespace

import pytest

from app.agent.agent_service import (
    build_execution_trace,
    extract_message_text,
    run_tripmate,
)


def test_extract_string_content():
    assert extract_message_text("Hello TripMate") == "Hello TripMate"


def test_extract_content_blocks():
    content = [
        {"type": "text", "text": "Hello "},
        {"type": "text", "text": "traveller!"},
    ]

    assert extract_message_text(content) == "Hello \ntraveller!"


def test_build_execution_trace():
    messages = [
        SimpleNamespace(
            type="ai",
            content="",
            tool_calls=[
                {
                    "name": "weather_forecast_tool",
                    "args": {
                        "city": "Tokyo",
                        "date_or_month": "tomorrow",
                    },
                }
            ],
        ),
        SimpleNamespace(
            type="tool",
            name="weather_forecast_tool",
            content='{"city": "Tokyo", "condition": "Clear sky"}',
        ),
        SimpleNamespace(
            type="ai",
            content="Tokyo will have clear weather tomorrow.",
            tool_calls=[],
        ),
    ]

    trace = build_execution_trace(messages)

    assert len(trace) == 2
    assert trace[0]["event"] == "tool_selected"
    assert trace[0]["tool"] == "weather_forecast_tool"
    assert trace[1]["event"] == "tool_result"
    assert trace[1]["status"] == "completed"


def test_run_tripmate_success(monkeypatch):
    class FakeAgent:
        def invoke(self, inputs, config = None):
            return {
                "messages": [
                    SimpleNamespace(
                        type="ai",
                        content="Hello! I am TripMate.",
                        tool_calls=[],
                    )
                ]
            }

    monkeypatch.setattr(
        "app.agent.agent_service.get_agent",
        lambda: FakeAgent(),
    )

    result = run_tripmate("Hello TripMate")

    assert result["answer"] == "Hello! I am TripMate."
    assert result["trace"] == []
    assert result["tools_used"] == []


def test_run_tripmate_with_tool(monkeypatch):
    class FakeAgent:
        def invoke(self, inputs, config = None):
            return {
                "messages": [
                    SimpleNamespace(
                        type="ai",
                        content="Hello I am tripmate.",
                        tool_calls=[
                            {
                                "name": "destination_guide_tool",
                                "args": {"query": "Tokyo attractions"},
                            }
                        ],
                    ),
                    SimpleNamespace(
                        type="tool",
                        name="destination_guide_tool",
                        content="Tokyo has several popular attractions.",
                    ),
                    SimpleNamespace(
                        type="ai",
                        content="Tokyo has several popular attractions.",
                        tool_calls=[],
                    ),
                ]
            }

    monkeypatch.setattr(
        "app.agent.agent_service.get_agent",
        lambda: FakeAgent(),
    )

    result = run_tripmate("What can I visit in Tokyo?")

    assert "popular attractions" in result["answer"]
    assert result["tools_used"] == ["destination_guide_tool"]
    assert len(result["trace"]) == 2


def test_run_tripmate_empty_query():
    with pytest.raises(ValueError):
        run_tripmate("")


def test_run_tripmate_whitespace_query():
    with pytest.raises(ValueError):
        run_tripmate("   ")

from app.agent.agent_service import (
    inspect_tool_result,
    build_execution_trace,
)


def test_inspect_successful_tool_result():
    result = inspect_tool_result(
        '{"ok": true, "city": "Tokyo"}'
    )

    assert result["ok"] is True


def test_inspect_failed_tool_result():
    result = inspect_tool_result(
        '{"ok": false, "error": "API unavailable"}'
    )

    assert result["ok"] is False


def test_failed_tool_is_marked_in_trace():
    from types import SimpleNamespace

    messages = [
        SimpleNamespace(
            type="ai",
            content="",
            tool_calls=[
                {
                    "name": "weather_forecast_tool",
                    "args": {
                        "city": "Tokyo",
                        "date_or_month": "tomorrow",
                    },
                }
            ],
        ),
        SimpleNamespace(
            type="tool",
            name="weather_forecast_tool",
            content='{"ok": false, "error": "API unavailable"}',
        ),
    ]

    trace = build_execution_trace(messages)

    assert trace[1]["event"] == "tool_result"
    assert trace[1]["status"] == "failed"
