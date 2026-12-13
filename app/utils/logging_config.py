
import json
import logging
from datetime import datetime, timezone

from app.config.settings import LOG_DIR


class JSONFormatter(logging.Formatter):
    """Format log records as structured JSON."""

    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Attach optional structured fields.
        for field in (
            "event",
            "request_id",
            "tool",
            "duration_ms",
            "status",
            "error_type",
        ):
            if hasattr(record, field):
                log_data[field] = getattr(record, field)

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data, ensure_ascii=False)


def setup_logging():
    """Configure application-wide logging once."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()

    if getattr(root_logger, "_tripmate_configured", False):
        return

    root_logger.setLevel(logging.INFO)

    file_handler = logging.FileHandler(
        LOG_DIR / "tripmate.log",
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(JSONFormatter())

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
    )

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    root_logger._tripmate_configured = True
