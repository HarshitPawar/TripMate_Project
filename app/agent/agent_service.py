
import json
import logging
import time
import uuid

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver

from app.config.settings import (
    GOOGLE_API_KEY,
    GEMINI_MODEL,
    validate_settings,
)
from app.agent.prompts import TRIPMATE_SYSTEM_PROMPT
from app.agent.tool_registry import TRIPMATE_TOOLS
from app.agent.validation import UserQuery
from app.utils.logging_config import setup_logging

setup_logging()

logger = logging.getLogger(__name__)

_agent = None
_checkpointer = InMemorySaver()


def get_agent():
    """Initialize the TripMate agent once."""

    global _agent

    if _agent is not None:
        return _agent

    validate_settings()

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        temperature=0,
        google_api_key=GOOGLE_API_KEY,
        max_retries=2,
    )

    _agent = create_agent(
        model=llm,
        tools=TRIPMATE_TOOLS,
        system_prompt=TRIPMATE_SYSTEM_PROMPT,
        checkpointer=_checkpointer,
    )

    logger.info(
        "Agent initialized.",
        extra={
            "event": "agent_initialized",
            "status": "success",
        },
    )

    return _agent


def extract_message_text(content) -> str:
    """Extract readable text from message content."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))

        return "\n".join(parts)

    return str(content)


def inspect_tool_result(content):
    """
    Inspect a serialized tool result.
    Return a parsed dictionary when possible.
    """

    if isinstance(content, dict):
        return content

    if isinstance(content, str):
        try:
            parsed = json.loads(content)
            if isinstance(parsed, dict):
                return parsed
        except (ValueError, TypeError):
            pass

    return None


def build_execution_trace(messages: list) -> list[dict]:
    """Build an observable trace of tool requests and results."""

    trace = []

    for message in messages:

        tool_calls = getattr(message, "tool_calls", None) or []

        for call in tool_calls:
            tool_name = call.get("name", "unknown")

            trace.append({
                "event": "tool_selected",
                "tool": tool_name,
                "arguments": call.get("args", {}),
                "status": "requested",
            })

        if getattr(message, "type", None) == "tool":
            content = message.content
            parsed = inspect_tool_result(content)

            succeeded = (
                parsed.get("ok") is not False
                if parsed is not None
                else True
            )

            trace.append({
                "event": "tool_result",
                "tool": getattr(message, "name", "unknown"),
                "status": "completed" if succeeded else "failed",
                "result": extract_message_text(content)[:1500],
            })

    return trace



def run_tripmate(query: str, thread_id: str | None = None) -> dict:
    """Validate and execute a TripMate request with conversation memory."""

    request_id = str(uuid.uuid4())
    started_at = time.perf_counter()

    # --------------------------------------------------
    # 1. Validate user query
    # --------------------------------------------------

    try:
        validated = UserQuery(query=query)
        clean_query = validated.query

    except Exception as error:
        logger.warning(
            "User query validation failed.",
            extra={
                "event": "validation_error",
                "request_id": request_id,
                "status": "rejected",
                "error_type": type(error).__name__,
            },
        )
        raise ValueError(str(error)) from error

    # --------------------------------------------------
    # 2. Initialize conversation thread
    # --------------------------------------------------

    if not thread_id:
        thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    logger.info(
        "Agent request started.",
        extra={
            "event": "agent_started",
            "request_id": request_id,
            "status": "started",
        },
    )

    try:
        # --------------------------------------------------
        # 3. Get agent
        # --------------------------------------------------

        agent = get_agent()

        # --------------------------------------------------
        # 4. Get previous conversation message count
        # --------------------------------------------------

        try:
            current_state = agent.get_state(config)

            previous_message_count = len(
                current_state.values.get("messages", [])
            )

        except Exception:
            previous_message_count = 0

        # --------------------------------------------------
        # 5. Invoke agent with conversation memory
        # --------------------------------------------------

        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": clean_query,
                    }
                ]
            },
            config=config,
        )

        messages = response.get("messages", [])

        if not messages:
            raise RuntimeError("The agent returned no messages.")

        # --------------------------------------------------
        # 6. Extract final answer
        # --------------------------------------------------

        final_message = messages[-1]
        answer = extract_message_text(final_message.content)

        if not answer.strip():
            raise RuntimeError("The agent returned an empty answer.")

        # --------------------------------------------------
        # 7. Build execution trace for current request only
        # --------------------------------------------------

        new_messages = messages[previous_message_count:]

        trace = build_execution_trace(new_messages)

        tools_used = list(
            dict.fromkeys(
                item["tool"]
                for item in trace
                if item["event"] == "tool_selected"
            )
        )

        # --------------------------------------------------
        # 8. Calculate execution duration
        # --------------------------------------------------

        duration_ms = round(
            (time.perf_counter() - started_at) * 1000,
            2,
        )

        # --------------------------------------------------
        # 9. Check failed tools
        # --------------------------------------------------

        failed_tools = [
            item["tool"]
            for item in trace
            if item["event"] == "tool_result"
            and item["status"] == "failed"
        ]

        request_status = "partial" if failed_tools else "success"

        # --------------------------------------------------
        # 10. Log successful completion
        # --------------------------------------------------

        logger.info(
            "Agent request completed.",
            extra={
                "event": "agent_completed",
                "request_id": request_id,
                "duration_ms": duration_ms,
                "status": request_status,
            },
        )

        # --------------------------------------------------
        # 11. Return response to caller
        # --------------------------------------------------

        return {
            "request_id": request_id,
            "thread_id": thread_id,
            "answer": answer,
            "trace": trace,
            "tools_used": tools_used,
            "duration_ms": duration_ms,
            "status": request_status,
        }

    except Exception as error:

        duration_ms = round(
            (time.perf_counter() - started_at) * 1000,
            2,
        )

        logger.exception(
            "Agent request failed.",
            extra={
                "event": "agent_failed",
                "request_id": request_id,
                "duration_ms": duration_ms,
                "status": "failed",
                "error_type": type(error).__name__,
            },
        )

        raise RuntimeError(
            "TripMate could not process your request. "
            "Please try again."
        ) from error
