"""Валидация и обработка пользовательского ввода."""

from typing import Optional


VALID_NICHES = ["бьюти", "еда", "образование", "услуги", "фитнес", "путешествия"]
VALID_PLATFORMS = ["VK", "Telegram", "Дзен"]
VALID_SCENARIOS = ["идея", "текст", "хештеги", "адаптируй", "ниши", "примеры", "помощь", "help", "q", "quit", "exit"]


class ValidationError(Exception):
    """Исключение для ошибок валидации ввода."""
    pass


def validate_niche(niche: str) -> str:
    """Валидирует название ниши.

    Args:
        niche: Название ниши от пользователя

    Returns:
        Нормализованное название ниши

    Raises:
        ValidationError: Если ниша невалидна
    """
    if not niche or not niche.strip():
        raise ValidationError("Ниша не может быть пустой")

    niche = niche.strip().lower()

    if niche not in VALID_NICHES:
        raise ValidationError(
            f"Ниша '{niche}' не найдена. Доступные: {', '.join(VALID_NICHES)}"
        )

    return niche


def validate_platform(platform: str) -> str:
    """Валидирует название платформы.

    Args:
        platform: Название платформы от пользователя

    Returns:
        Нормализованное название платформы
    """
    if not platform or not platform.strip():
        return "VK"

    platform = platform.strip()

    # Нормализация: VK -> VK, telegram -> Telegram, дзен -> Дзен
    platform_map = {
        "vk": "VK",
        "telegram": "Telegram",
        "тг": "Telegram",
        "дзен": "Дзен",
        "zen": "Дзен",
    }

    normalized = platform_map.get(platform.lower(), platform)

    if normalized not in VALID_PLATFORMS:
        raise ValidationError(
            f"Платформа '{platform}' не найдена. Доступные: {', '.join(VALID_PLATFORMS)}"
        )

    return normalized


def validate_idea_index(index_str: str, max_index: int) -> int:
    """Валидирует номер идеи.

    Args:
        index_str: Строка с номером от пользователя
        max_index: Максимальное количество идей

    Returns:
        Номер идеи (int)

    Raises:
        ValidationError: Если номер невалиден
    """
    if not index_str or not index_str.strip():
        return 1

    try:
        index = int(index_str.strip())
    except ValueError:
        raise ValidationError(
            f"Номер идеи должен быть числом, а не '{index_str}'"
        )

    if index < 1 or index > max_index:
        raise ValidationError(
            f"Номер идеи должен быть от 1 до {max_index}, а не {index}"
        )

    return index


def validate_text_length(text: str, min_length: int = 5, max_length: int = 5000) -> str:
    """Валидирует длину текста.

    Args:
        text: Текст для проверки
        min_length: Минимальная длина
        max_length: Максимальная длина

    Returns:
        Валидированный текст

    Raises:
        ValidationError: Если текст невалиден
    """
    if not text or not text.strip():
        raise ValidationError("Текст не может быть пустым")

    text = text.strip()

    if len(text) < min_length:
        raise ValidationError(
            f"Текст слишком короткий ({len(text)} символов). "
            f"Минимум: {min_length} символов"
        )

    if len(text) > max_length:
        raise ValidationError(
            f"Текст слишком длинный ({len(text)} символов). "
            f"Максимум: {max_length} символов"
        )

    return text


def validate_scenario(scenario: str) -> str:
    """Валидирует сценарий.

    Args:
        scenario: Название сценария от пользователя

    Returns:
        Нормализованный сценарий

    Raises:
        ValidationError: Если сценарий невалиден
    """
    if not scenario or not scenario.strip():
        return "помощь"

    scenario = scenario.strip().lower()

    if scenario not in VALID_SCENARIOS:
        raise ValidationError(
            f"Сценарий '{scenario}' не найден. "
            f"Доступные: {', '.join(s for s in VALID_SCENARIOS if s not in ('q', 'quit', 'exit'))}"
        )

    return scenario


def is_exit_command(input_str: str) -> bool:
    """Проверяет, является ли ввод командой выхода.

    Args:
        input_str: Ввод пользователя

    Returns:
        True если это команда выхода
    """
    return input_str.strip().lower() in ("q", "quit", "exit", "выход", "q", "0")


def parse_command(input_str: str) -> tuple[str, list[str]]:
    """Парсит ввод пользователя на сценарий и аргументы.

    Args:
        input_str: Ввод пользователя

    Returns:
        Кортеж (сценарий, [аргументы])
    """
    if not input_str or not input_str.strip():
        return "помощь", []

    parts = input_str.strip().split(maxsplit=1)
    scenario = parts[0].lower()
    args = parts[1].split() if len(parts) > 1 else []

    return scenario, args


def format_niche_display(niche: str) -> str:
    """Форматирует нишу для отображения.

    Args:
        niche: Название ниши

    Returns:
        Отформатированное название
    """
    display_map = {
        "бьюти": "Бьюти (красота и уход)",
        "еда": "Еда (рецепты и кулинария)",
        "образование": "Образование (курсы и обучение)",
        "услуги": "Услуги (ремонт и подрядчики)",
        "фитнес": "Фитнес (тренировки и здоровье)",
        "путешествия": "Путешествия (туры и маршруты)",
    }
    return display_map.get(niche, niche.title())


def suggest_similar_niche(invalid_niche: str) -> Optional[str]:
    """Предлагает похожую нишу если введена неправильная.

    Args:
        invalid_niche: Невалидная ниша

    Returns:
        Предложение похожей ниши или None
    """
    suggestions = {
        "косметик": "бьюти",
        "красот": "бьюти",
        "уход": "бьюти",
        "рецепт": "еда",
        "кулинар": "еда",
        "готовк": "еда",
        "учеб": "образование",
        "курс": "образование",
        "ремонт": "услуги",
        "подрядчик": "услуги",
        "трениров": "фитнес",
        "спорт": "фитнес",
        "упражн": "фитнес",
        "путешеств": "путешествия",
        "тур": "путешествия",
        "маршрут": "путешествия",
        "отдых": "путешествия",
    }

    invalid_lower = invalid_niche.lower()
    for keyword, valid_niche in suggestions.items():
        if keyword in invalid_lower:
            return valid_niche

    return None


def get_help_text() -> str:
    """Возвращает текст помощи по командам."""
    return """
Доступные сценарии:
  идея <ниша>          — 5 идей для поста
  текст <ниша> <номер> — черновик поста
  хештеги <ниша> [пл]  — подбор хештегов (VK/Telegram)
  адаптируй <текст> [пл] — переделать под платформу
  ниши                 — список доступных ниш
  примеры              — примеры постов
  помощь               — это сообщение

Выход: q, quit, exit, 0

Примеры:
  > идея бьюти
  > текст образование 2
  > хештеги еда VK
  > адаптируй "Текст поста" Дзен
"""
