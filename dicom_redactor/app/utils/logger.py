import logging
import sys
from pathlib import Path
from typing import Optional


class Logger:
    _instance: Optional[logging.Logger] = None

    @classmethod
    def get_logger(cls, name: str = "dicom_redactor", config: Optional[dict] = None):
        if cls._instance is not None:
            return cls._instance

        logger = logging.getLogger(name)

        if config:
            level = getattr(logging, config.get("level", "INFO"))
            log_format = config.get(
                "format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
            log_file = config.get("file")
            console = config.get("console", True)
        else:
            level = logging.INFO
            log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            log_file = None
            console = True

        logger.setLevel(level)

        formatter = logging.Formatter(log_format)

        if console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        cls._instance = logger
        return logger
