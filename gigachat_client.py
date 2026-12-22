"""Интеграция с GigaChat API для генерации контента."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from logger import log_error, log_request, log_success, logger

# Загрузка .env из корня проекта
_project_root = Path(__file__).parent
load_dotenv(_project_root / ".env")

from gigachat import GigaChat
from gigachat.models import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatMessage,
)

from system_prompt import get_system_prompt


class GigaChatClient:
    """Клиент для работы с GigaChat API."""

    DEFAULT_MODEL = "GigaChat Pro"

    def __init__(
        self,
        credentials: Optional[str] = None,
        scope: Optional[str] = None,
        verify_ssl: Optional[bool] = None,
        model: Optional[str] = None,
    ):
        self.credentials = credentials or os.getenv("GIGACHAT_CREDENTIALS", "")
        self.scope = scope or os.getenv("GIGACHAT_SCOPE", "POST")
        ssl_val = os.getenv("GIGACHAT_VERIFY_SSL", "true").lower()
        self.verify_ssl = verify_ssl if verify_ssl is not None else ssl_val == "true"
        self.model = model or os.getenv("GIGACHAT_MODEL", self.DEFAULT_MODEL)
        self._chat: Optional[GigaChat] = None
        logger.info("GigaChatClient инициализирован: model=%s", self.model)

    def _get_client(self) -> GigaChat:
        """Ленивая инициализация клиента GigaChat."""
        if self._chat is None:
            self._chat = GigaChat(
                credentials=self.credentials,
                scope=self.scope,
                verify_ssl_certs=self.verify_ssl,
                model=self.model,
            )
        return self._chat

    def generate(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        niche: Optional[str] = None,
        platform: Optional[str] = None,
    ) -> str:
        """Генерирует ответ от GigaChat."""
        chat = self._get_client()

        if system_prompt is None:
            system_prompt = get_system_prompt()

        # Добавляем контекст ниши и платформы в системный промпт
        context_parts = [system_prompt]
        if niche:
            context_parts.append(f"\nТекущая ниша: {niche}")
        if platform:
            context_parts.append(f"Текущая платформа: {platform}")

        try:
            log_request(self.model, niche or "", platform or "", len(user_message))
            request = ChatCompletionRequest(
                messages=[
                    ChatMessage(
                        role="system",
                        content="\n".join(context_parts),
                    ),
                    ChatMessage(role="user", content=user_message),
                ],
            )
            response = chat._chat_create(request)
            log_success("Ответ от GigaChat получен")
            return self._extract_text(response)
        except Exception as e:
            log_error(e, "GigaChat API")
            return (
                f"Ошибка при обращении к GigaChat: {e}\n\n"
                "(Это учебный проект — для работы нужен токен GigaChat)"
            )

    @staticmethod
    def _extract_text(response: ChatCompletionResponse) -> str:
        """Извлекает текст из ответа API."""
        if response and response.messages:
            first_msg = response.messages[0]
            if first_msg and first_msg.content:
                part = first_msg.content[0]
                if hasattr(part, "text"):
                    return part.text
        return "(пустой ответ от модели)"

    def close(self) -> None:
        """Закрывает соединение."""
        if self._chat:
            self._chat.close()
            self._chat = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
