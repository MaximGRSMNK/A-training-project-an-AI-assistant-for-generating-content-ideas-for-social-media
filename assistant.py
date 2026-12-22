"""Ядро ассистента — оркестрация базы знаний и GigaChat."""

from typing import Optional

from logger import logger

from knowledge_base import KnowledgeBase
from gigachat_client import GigaChatClient


class ContentAssistant:
    """ИИ-ассистент для генерации контента."""

    def __init__(self, csv_path: Optional[str] = None):
        self.kb = KnowledgeBase(csv_path)
        self.client = GigaChatClient()
        logger.info("ContentAssistant инициализирован")

    # ── Сценарий: идея ──────────────────────────────────────────────

    def generate_ideas(
        self,
        niche: str,
        platform: str = "VK",
        use_api: bool = True,
    ) -> str:
        """Генерирует 5 идей для поста."""
        logger.info("Генерация идей: niche=%s, platform=%s", niche, platform)
        themes = self.kb.get_themes(niche, count=5)
        if not themes:
            logger.warning("Темы не найдены для ниши: %s", niche)
            return f"Для ниши «{niche}» темы не найдены. Добавьте их в базу знаний."

        # Формируем контекст из базы знаний
        context_lines = []
        for i, theme in enumerate(themes, 1):
            context_lines.append(
                f"{i}. {theme.content} — рубрика: {theme.notes}"
            )
        knowledge_context = "\n".join(context_lines)

        if not use_api:
            return f"Идеи для ниши «{niche}»:\n\n{knowledge_context}"

        prompt = (
            f"Сгенерируй 5 идей для поста в нише «{niche}».\n\n"
            f"Используй эти темы из базы знаний:\n{knowledge_context}\n\n"
            f"К каждой идее добавь: заголовок (1 строка) и зачем это читать (1 строка)."
        )
        return self.client.generate(prompt, niche=niche, platform=platform)

    # ── Сценарий: текст ─────────────────────────────────────────────

    def generate_text(
        self,
        niche: str,
        idea_index: int,
        platform: str = "VK",
        use_api: bool = True,
    ) -> str:
        """Генерирует черновик поста по выбранной идее."""
        logger.info("Генерация текста: niche=%s, idea=%d", niche, idea_index)
        themes = self.kb.get_themes(niche, count=5)
        if idea_index < 1 or idea_index > len(themes):
            logger.warning("Неверный номер идеи: %d", idea_index)
            return f"Доступно идей: 1–{len(themes)}. Укажите номер."

        theme = themes[idea_index - 1]
        cta = self.kb.get_cta(niche)

        prompt = (
            f"Напиши черновик поста по идее №{idea_index}.\n\n"
            f"Тема: {theme.content}\n"
            f"Рубрика: {theme.notes}\n"
            f"Ниша: {niche}\n"
            f"Платформа: {platform}\n"
        )
        if cta:
            prompt += f"Призыв к действию: {cta}\n"

        prompt += (
            "\nСтруктура: проблема → решение → призыв к действию.\n"
            "Заголовок жирным, 3 абзаца, призыв отдельной строкой.\n"
            "Все цифры помечай как «[цифра из источника]»."
        )
        return self.client.generate(prompt, niche=niche, platform=platform)

    # ── Сценарий: хештеги ───────────────────────────────────────────

    def generate_hashtags(
        self,
        niche: str,
        platform: str = "VK",
    ) -> str:
        """Генерирует хештеги для ниши и платформы."""
        tags = self.kb.get_hashtags(niche, platform)
        if not tags:
            return f"Хештеги для «{niche}» + «{platform}» не найдены в базе знаний."

        if platform == "VK":
            return f"Хештеги (VK):\n{tags}"
        elif platform == "Telegram":
            return f"Хештеги (Telegram — рубрикатор):\n{tags}"
        else:
            return f"Хештеги:\n{tags}"

    # ── Сценарий: адаптируй ─────────────────────────────────────────

    def adapt_post(
        self,
        text: str,
        target_platform: str,
        niche: Optional[str] = None,
    ) -> str:
        """Адаптирует текст под другую платформу."""
        prompt = (
            f"Адаптируй этот текст под {target_platform}:\n\n"
            f"Текст:\n{text}\n\n"
        )
        if niche:
            prompt += f"Ниша: {niche}\n"

        if target_platform == "VK":
            prompt += "Сделай длиннее, добавь вопрос в конце."
        elif target_platform == "Telegram":
            prompt += (
                "Сделай короче, первую строку как заголовок, "
                "убери лишнее."
            )
        elif target_platform == "Дзен":
            prompt += (
                "Добавь заголовок-крючок, подзаголовок, "
                "разбей на 2 абзаца."
            )
        else:
            prompt += f"Адаптируй под {target_platform}."

        return self.client.generate(prompt, niche=niche)

    # ── Справка ─────────────────────────────────────────────────────

    def list_niches(self) -> str:
        """Выводит список доступных ниш."""
        niches = self.kb.get_all_niches()
        return f"Доступные ниши: {', '.join(niches)}"

    def close(self) -> None:
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
