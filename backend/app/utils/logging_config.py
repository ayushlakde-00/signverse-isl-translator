"""
Structured logging setup. Logs to console always; additionally logs to a
rotating file under backend/logs/ when not in TESTING mode, so production
deployments retain history without unbounded disk growth.
"""
import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(app):
    log_level = getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger("isl_translator")
    logger.setLevel(log_level)
    logger.handlers.clear()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if not app.config.get("TESTING"):
        log_dir = os.path.join(os.path.dirname(__file__), "..", "..", "logs")
        os.makedirs(log_dir, exist_ok=True)
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "app.log"), maxBytes=5 * 1024 * 1024, backupCount=5
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Route Flask's own logger through the same handlers for consistency.
    app.logger.handlers = logger.handlers
    app.logger.setLevel(log_level)

    return logger
