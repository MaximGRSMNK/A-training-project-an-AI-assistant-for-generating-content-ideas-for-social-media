"""Unit-тесты для knowledge_base.py."""

import csv
import os
import tempfile
from pathlib import Path

import pytest

from knowledge_base import KnowledgeBase, KnowledgeItem


@pytest.fixture
def csv_path():
    """Создаёт временный CSV файл для тестов."""
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".csv",
        encoding="utf-8",
        delete=False,
    ) as f:
        writer = csv.writer(f)
        writer.writerow(["type", "niche", "platform", "content", "notes"])
        # Themes
        writer.writerow(["theme", "бьюти", "general", "Мифы об уходе", "Чек-лист"])
        writer.writerow(["theme", "бьюти", "general", "Как выбрать крем", "Гид"])
        writer.writerow(["theme", "еда", "general", "Быстрый ужин", "Рецепт"])
        # Hashtags
        writer.writerow(["hashtag", "бьюти", "VK", "#тег1 #тег2", "2 тега"])
        writer.writerow(["hashtag", "еда", "Telegram", "Рецепты / Еда", "Рубрикатор"])
        writer.writerow(["hashtag", "general", "VK", "#общие #теги", "Сквозные"])
        # CTAs
        writer.writerow(["cta", "бьюти", "general", "Сохраните пост", "Гид"])
        writer.writerow(["cta", "еда", "general", "Попробуйте", "Рецепт"])
        temp_path = f.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def kb(csv_path):
    """Создаёт экземпляр KnowledgeBase из тестового CSV."""
    return KnowledgeBase(csv_path)


class TestKnowledgeBaseLoad:
    """Тесты загрузки базы знаний."""

    def test_load_all_items(self, kb):
        assert len(kb.items) == 8

    def test_item_types(self, kb):
        types = {item.type for item in kb.items}
        assert types == {"theme", "hashtag", "cta"}

    def test_empty_csv(self):
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            encoding="utf-8",
            delete=False,
        ) as f:
            writer = csv.writer(f)
            writer.writerow(["type", "niche", "platform", "content", "notes"])
            temp_path = f.name
        try:
            kb = KnowledgeBase(temp_path)
            assert len(kb.items) == 0
        finally:
            os.unlink(temp_path)


class TestGetThemes:
    """Тесты получения тем."""

    def test_get_themes_by_niche(self, kb):
        themes = kb.get_themes("бьюти")
        assert len(themes) == 2
        assert all(t.type == "theme" for t in themes)
        assert all(t.niche == "бьюти" for t in themes)

    def test_get_themes_count_limit(self, kb):
        themes = kb.get_themes("бьюти", count=1)
        assert len(themes) == 1

    def test_get_themes_unknown_niche(self, kb):
        themes = kb.get_themes("неизвестная")
        assert len(themes) == 0

    def test_get_themes_different_niche(self, kb):
        themes = kb.get_themes("еда")
        assert len(themes) == 1
        assert themes[0].content == "Быстрый ужин"


class TestGetHashtags:
    """Тесты получения хештегов."""

    def test_get_hashtags_niche_vk(self, kb):
        tags = kb.get_hashtags("бьюти", "VK")
        assert tags == "#тег1 #тег2"

    def test_get_hashtags_niche_telegram(self, kb):
        tags = kb.get_hashtags("еда", "Telegram")
        assert tags == "Рецепты / Еда"

    def test_get_hashtags_fallback_general(self, kb):
        tags = kb.get_hashtags("неизвестная", "VK")
        assert tags == "#общие #теги"

    def test_get_hashtags_no_match(self, kb):
        tags = kb.get_hashtags("неизвестная", "неизвестная")
        assert tags is None


class TestGetCTA:
    """Тесты получения призывов к действию."""

    def test_get_cta_existing(self, kb):
        cta = kb.get_cta("бьюти")
        assert cta == "Сохраните пост"

    def test_get_cta_different_niche(self, kb):
        cta = kb.get_cta("еда")
        assert cta == "Попробуйте"

    def test_get_cta_unknown(self, kb):
        cta = kb.get_cta("неизвестная")
        assert cta is None


class TestGetAllNiches:
    """Тесты получения списка ниш."""

    def test_get_all_niches(self, kb):
        niches = kb.get_all_niches()
        assert niches == ["бьюти", "еда"]

    def test_niches_sorted(self, kb):
        niches = kb.get_all_niches()
        assert niches == sorted(niches)

    def test_general_not_in_niches(self, kb):
        niches = kb.get_all_niches()
        assert "general" not in niches


class TestGetThemeByNote:
    """Тесты поиска тем по заметке."""

    def test_find_theme_by_note(self, kb):
        theme = kb.get_theme_by_note("бьюти", "чек")
        assert theme == "Мифы об уходе"

    def test_find_theme_case_insensitive(self, kb):
        theme = kb.get_theme_by_note("бьюти", "ЧЕК")
        assert theme == "Мифы об уходе"

    def test_find_theme_no_match(self, kb):
        theme = kb.get_theme_by_note("бьюти", "не найдено")
        assert theme is None


class TestKnowledgeItem:
    """Тесты dataclass KnowledgeItem."""

    def test_create_item(self):
        item = KnowledgeItem(
            type="theme",
            niche="тест",
            platform="VK",
            content="Тестовая тема",
            notes="Заметка",
        )
        assert item.type == "theme"
        assert item.niche == "тест"
        assert item.platform == "VK"
        assert item.content == "Тестовая тема"
        assert item.notes == "Заметка"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
