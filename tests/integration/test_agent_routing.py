
import os

import pytest

from app.agent.agent_service import run_tripmate


pytestmark = pytest.mark.integration


@pytest.fixture(autouse=True)
def require_integration_opt_in():
    if os.getenv("RUN_AGENT_INTEGRATION") != "1":
        pytest.skip(
            "Set RUN_AGENT_INTEGRATION=1 to run live Gemini tests."
        )


def test_weather_question_selects_weather_tool():
    result = run_tripmate(
        "What is the weather in Tokyo tomorrow?"
    )

    assert "weather_forecast_tool" in result["tools_used"]


def test_destination_question_selects_rag_tool():
    result = run_tripmate(
        "What are the popular tourist attractions in Tokyo?"
    )

    assert "destination_guide_tool" in result["tools_used"]


def test_packing_question_uses_both_tools():
    result = run_tripmate(
        "I am visiting Tokyo tomorrow. "
        "What should I pack based on the weather and "
        "destination travel guidance?"
    )

    assert "weather_forecast_tool" in result["tools_used"]
    assert "destination_guide_tool" in result["tools_used"]


def test_greeting_does_not_call_tools():
    result = run_tripmate(
        "Hello! What can you help me with?"
    )

    assert result["tools_used"] == []
