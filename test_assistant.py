"""Unit-тесты для assistant.py."""

import os
import tempfile
from unittest.mock import MagicMock, patch

import pytest

from assistant import ContentAssistant


@pytest.fixture
def csv_path():
    """Создаёт временный CSV файл для тестов."""
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".csv",
        encoding="utf-8",
        delete=False,
    ) as f:
        f.write("type,niche,platform,content,notes\n")
        f.write("theme,бьюти,general,Тема 1,Рубрика А\n")
        f.write("theme,бьюти,general,Тема 2,Рубрика Б\n")
        f.write("theme,еда,general,Тема 3,Рубрика В\n")
        f.write("hashtag,бьюти,VK,#тег1 #тег2,Описание\n")
        f.write("hashtag,еда,Telegram,Тег1 / Тег2,Описание\n")
        f.write("cta,бьюти,general,Призыв 1,Рубрика А\n")
        temp_path = f.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def assistant(csv_path):
    """Создаёт экземпляр ContentAssistant с моковым GigaChat."""
    with patch("assistant.GigaChatClient") as mock_client:
        mock_client.return_value.generate.return_value = "Тестовый ответ"
        assistant = ContentAssistant(csv_path)
        yield assistant


class TestGenerateIdeas:
    """Тесты генерации идей."""

    def test_generate_ideas_no_api(self, assistant):
        result = assistant.generate_ideas("бьюти", "VK", use_api=False)
        assert "Идеи для ниши" in result
        assert "Тема 1" in result
        assert "Тема 2" in result

    def test_generate_ideas_unknown_niche(self, assistant):
        result = assistant.generate_ideas("неизвестная", use_api=False)
        assert "не найдены" in result

    def test_generate_ideas_with_api(self, assistant):
        result = assistant.generate_ideas("бьюти", "VK", use_api=True)
        assert result == "Тестовый ответ"


class TestGenerateText:
    """Тесты генерации текста."""

    def test_generate_text_valid(self, assistant):
        result = assistant.generate_text("бьюти", 1, "VK", use_api=True)
        assistant.client.generate.assert_called_once()
        call_args = assistant.client.generate.call_args
        assert "бьюти" in str(call_args)

    def test_generate_text_invalid_index(self, assistant):
        result = assistant.generate_text("бьюти", 5, use_api=False)
        assert "Доступно идей" in result

    def test_generate_text_index_zero(self, assistant):
        result = assistant.generate_text("бьюти", 0, use_api=False)
        assert "Доступно идей" in result

    def test_generate_text_with_cta(self, assistant):
        result = assistant.generate_text("бьюти", 1, "VK", use_api=True)
        assistant.client.generate.assert_called_once()
        call_args = assistant.client.generate.call_args
        assert "Призыв 1" in str(call_args)


class TestGenerateHashtags:
    """Тесты генерации хештегов."""

    def test_generate_hashtags_vk(self, assistant):
        result = assistant.generate_hashtags("бьюти", "VK")
        assert "#тег1 #тег2" in result
        assert "VK" in result

    def test_generate_hashtags_telegram(self, assistant):
        result = assistant.generate_hashtags("еда", "Telegram")
        assert "Тег1 / Тег2" in result
        assert "Telegram" in result

    def test_generate_hashtags_unknown(self, assistant):
        result = assistant.generate_hashtags("неизвестная", "VK")
        assert "не найдены" in result


class TestAdaptPost:
    """Тесты адаптации поста."""

    def test_adapt_post_vk(self, assistant):
        result = assistant.adapt_post("Текст", "VK", "бьюти")
        assistant.client.generate.assert_called_once()
        call_args = assistant.client.generate.call_args
        assert "VK" in str(call_args)

    def test_adapt_post_telegram(self, assistant):
        result = assistant.adapt_post("Текст", "Telegram", "еда")
        assistant.client.generate.assert_called_once()
        call_args = assistant.client.generate.call_args
        assert "Telegram" in str(call_args)

    def test_adapt_post_dzen(self, assistant):
        result = assistant.adapt_post("Текст", "Дзен", "бьюти")
        assistant.client.generate.assert_called_once()
        call_args = assistant.client.generate.call_args
        assert "Дзен" in str(call_args)


class TestListNiches:
    """Тесты получения списка ниш."""

    def test_list_niches(self, assistant):
        result = assistant.list_niches()
        assert "бьюти" in result
        assert "еда" in result


class TestContextManager:
    """Тесты контекстного менеджера."""

    def test_enter(self, assistant):
        assert assistant.__enter__() is assistant

    def test_exit(self, assistant):
        assistant.__exit__(None, None, None)
        # Не должно быть ошибки


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
