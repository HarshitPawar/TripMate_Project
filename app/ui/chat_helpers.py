
def format_trace(trace: list) -> list[dict]:
    """Convert execution trace entries into UI-friendly dictionaries."""

    formatted = []

    for item in trace:
        if not isinstance(item, dict):
            continue

        formatted.append({
            "tool": item.get("tool", "Unknown tool"),
            "arguments": item.get("arguments", item.get("args", {})),
            "status": item.get("status", "unknown"),
            "error": item.get("error"),
        })

    return formatted


def get_tool_label(tool_name: str) -> str:
    """Return a readable name for a backend tool."""

    labels = {
        "destination_guide_tool": "Destination Guide Search",
        "weather_forecast_tool": "Weather Forecast",
    }

    return labels.get(tool_name, tool_name.replace("_", " ").title())


def get_status_icon(status: str) -> str:
    """Return an icon representing tool execution status."""

    if status in ("completed", "success"):
        return "✅"

    if status in ("failed", "error"):
        return "❌"

    if status == "requested":
        return "🔄"

    return "ℹ️"
