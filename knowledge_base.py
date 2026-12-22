"""Модуль загрузки и управления базой знаний ассистента."""

import csv
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class KnowledgeItem:
    """Элемент базы знаний."""
    type: str  # theme, hashtag, cta
    niche: str
    platform: str
    content: str
    notes: str


class KnowledgeBase:
    """Загрузка и фильтрация базы знаний из CSV."""

    def __init__(self, csv_path: Optional[str] = None):
        if csv_path is None:
            csv_path = os.path.join(os.path.dirname(__file__), "content_assistant_knowledge.csv")
        self.items: list[KnowledgeItem] = []
        self._load(csv_path)

    def _load(self, path: str) -> None:
        with open(path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.items.append(KnowledgeItem(**row))

    def get_themes(self, niche: str, count: int = 5) -> list[KnowledgeItem]:
        """Получить темы для ниши."""
        themes = [
            item for item in self.items
            if item.type == "theme" and item.niche == niche
        ]
        return themes[:count]

    def get_hashtags(self, niche: str, platform: str) -> Optional[str]:
        """Получить хештеги для ниши и платформы."""
        for item in self.items:
            if (item.type == "hashtag"
                    and item.niche == niche
                    and item.platform == platform):
                return item.content
        # Fallback: general hashtags
        for item in self.items:
            if (item.type == "hashtag"
                    and item.niche == "general"
                    and item.platform == platform):
                return item.content
        return None

    def get_cta(self, niche: str) -> Optional[str]:
        """Получить призыв к действию для ниши."""
        for item in self.items:
            if item.type == "cta" and item.niche == niche:
                return item.content
        return None

    def get_all_niches(self) -> list[str]:
        """Получить список всех доступных ниш."""
        niches = set()
        for item in self.items:
            if item.type == "theme" and item.niche != "general":
                niches.add(item.niche)
        return sorted(niches)

    def get_theme_by_note(self, niche: str, note_keyword: str) -> Optional[str]:
        """Найти тему по ключевому слову в заметке."""
        for item in self.items:
            if (item.type == "theme"
                    and item.niche == niche
                    and note_keyword.lower() in item.notes.lower()):
                return item.content
        return None
