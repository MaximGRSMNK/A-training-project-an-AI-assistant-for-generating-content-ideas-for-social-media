"""Модуль логирования для проекта."""

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv(Path(__file__).parent / ".env")

# Форматирование логов
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M"

# Уровень логирования из окружения или INFO по умолчанию
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


def setup_logger(
    name: str,
    level: str = LOG_LEVEL,
    log_file: str | None = None,
) -> logging.Logger:
    """Настраивает и возвращает логгер.

    Args:
        name: Имя логгера (обычно __name__)
        level: Уровень логирования (DEBUG, INFO, WARNING, ERROR)
        log_file: Путь к файлу для записи логов (None = только консоль)

    Returns:
        Настроенный логгер
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Очистка предыдущих handler'ов
    logger.handlers.clear()

    # Handler для консоли
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
    console_handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
    logger.addHandler(console_handler)

    # Handler для файла (если указан)
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s.%(funcName)s:%(lineno)d: %(message)s",
            datefmt=DATE_FORMAT,
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


# Готовый логгер для импорта
logger = setup_logger("content_assistant")


def log_request(model: str, niche: str, platform: str, prompt_length: int) -> None:
    """Логирует запрос к API."""
    logger.debug(
        "API запрос: model=%s, niche=%s, platform=%s, prompt_length=%d",
        model,
        niche,
        platform,
        prompt_length,
    )


def log_error(error: Exception, context: str = "") -> None:
    """Логирует ошибку с контекстом."""
    logger.error("Ошибка [%s]: %s: %s", context, type(error).__name__, str(error))


def log_success(message: str) -> None:
    """Логирует успешное завершение."""
    logger.info("[OK] %s", message)
