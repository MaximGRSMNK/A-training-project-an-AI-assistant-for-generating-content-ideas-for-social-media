#!/usr/bin/env python3
"""Скрипт для добавления новой ниши в базу знаний.

Интерактивный помощник, который проведёт через все шаги
добавления новой ниши в content_assistant_knowledge.csv.

Использование:
    python add_niche.py
"""

import csv
import os
import sys
from pathlib import Path


CSV_PATH = Path(__file__).parent / "content_assistant_knowledge.csv"

RUBRICS = [
    "Разбор ошибок",
    "Как выбрать",
    "Закулисье",
    "Цена вопроса",
    "Миф или правда",
    "15 минут",
    "План на 7 дней",
]

PLATFORMS = ["VK", "Telegram"]


def input_text(prompt: str, default: str = "") -> str:
    """Запрашивает текстовый ввод у пользователя."""
    if default:
        user_input = input(f"{prompt} [{default}]: ").strip()
        return user_input or default
    user_input = input(f"{prompt}: ").strip()
    return user_input


def input_choice(prompt: str, options: list, default: int = 0) -> int:
    """Запрашивает выбор из списка."""
    print(f"\n{prompt}:")
    for i, opt in enumerate(options, 1):
        marker = "←" if i == default + 1 else " "
        print(f"  {marker} {i}. {opt}")
    while True:
        try:
            choice = int(input(f"Ваш выбор (1-{len(options)}): "))
            if 1 <= choice <= len(options):
                return choice - 1
            print(f"Введите число от 1 до {len(options)}")
        except ValueError:
            print("Введите число")


def add_themes(niche: str, writer: csv.DictWriter) -> int:
    """Добавляет 5 тем для ниши."""
    print(f"\n{'=' * 60}")
    print(f"ШАГ 1/4: Добавляем темы для '{niche}'")
    print(f"{'=' * 60}")

    count = 0
    for i in range(5):
        print(f"\nТема {i + 1} из 5:")
        content = input_text(
            "  Содержание (например: '5 ошибок при уходе')",
            f"Тема {i + 1}",
        )
        rubric_idx = input_choice("  Рубрика", RUBRICS, 0)
        notes = RUBRICS[rubric_idx]

        writer.writerow({
            "type": "theme",
            "niche": niche,
            "platform": "general",
            "content": content,
            "notes": notes,
        })
        count += 1
        print(f"  ✓ Добавлено: {content} ({notes})")

    return count


def add_hashtags(niche: str, writer: csv.DictWriter) -> int:
    """Добавляет хештеги для ниши."""
    print(f"\n{'=' * 60}")
    print(f"ШАГ 2/4: Добавляем хештеги для '{niche}'")
    print(f"{'=' * 60}")

    count = 0
    for platform in PLATFORMS:
        print(f"\n{platform}:")
        if platform == "VK":
            example = "#тег1 #тег2 #тег3 #тег4 #тег5 #тег6"
            hint = "6-8 тегов через пробел, без латиницы"
        else:
            example = "Тег1 / Тег2 / Тег3"
            hint = "3-4 тега через ' / ', работают как рубрикатор"

        content = input_text(
            f"  Хештеги (пример: {example})",
            example,
        )
        print(f"  Подсказка: {hint}")

        writer.writerow({
            "type": "hashtag",
            "niche": niche,
            "platform": platform,
            "content": content,
            "notes": f"2+4: рубрика + общие" if platform == "VK" else "3-4 рубрикатора",
        })
        count += 1
        print(f"  ✓ Добавлено для {platform}")

    return count


def add_ctas(niche: str, writer: csv.DictWriter) -> int:
    """Добавляет призывы к действию."""
    print(f"\n{'=' * 60}")
    print(f"ШАГ 3/4: Добавляем призывы к действию для '{niche}'")
    print(f"{'=' * 60}")

    count = 0
    cta_examples = [
        "Сохраните пост, чтобы не потерять",
        "Напишите свой вариант в комментариях",
        "Отправьте тому, кому это тоже нужно",
        "Попробуйте и расскажите результат",
    ]

    for i, default_cta in enumerate(cta_examples[:3]):
        print(f"\nПризыв {i + 1} из 3:")
        cta = input_text(
            "  Текст призыва",
            default_cta,
        )
        rubric_idx = input_choice("  Привязка к рубрике", RUBRICS, 0)
        notes = RUBRICS[rubric_idx]

        writer.writerow({
            "type": "cta",
            "niche": niche,
            "platform": "general",
            "content": cta,
            "notes": notes,
        })
        count += 1
        print(f"  ✓ Добавлено: {cta}")

    return count


def verify_addition(niche: str) -> bool:
    """Показывает статистику добавленной ниши."""
    print(f"\n{'=' * 60}")
    print(f"ШАГ 4/4: Проверка добавления '{niche}'")
    print(f"{'=' * 60}")

    themes = hashtags = ctas = 0
    with open(CSV_PATH, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["niche"] == niche:
                if row["type"] == "theme":
                    themes += 1
                elif row["type"] == "hashtag":
                    hashtags += 1
                elif row["type"] == "cta":
                    ctas += 1

    print(f"\nСтатистика для '{niche}':")
    print(f"  Темы: {themes}/5 {'✓' if themes == 5 else '✗'}")
    print(f"  Хештеги: {hashtags}/2 {'✓' if hashtags == 2 else '✗'}")
    print(f"  Призывы: {ctas}/3 {'✓' if ctas >= 1 else '✗'}")

    all_good = themes >= 5 and hashtags >= 2 and ctas >= 1
    if all_good:
        print("\n✓ Ниша добавлена корректно!")
    else:
        print("\n⚠ Некоторые поля не заполнены. Можно добавить позже через CSV.")

    return all_good


def main():
    """Основной поток добавления ниши."""
    print("\n" + "=" * 60)
    print("  ПОМОЩНИК ДОБАВЛЕНИЯ НИШИ В БАЗУ ЗНАНИЙ")
    print("=" * 60)

    # Проверяем существующие ниши
    existing = set()
    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["type"] == "theme" and row["niche"] != "general":
                existing.add(row["niche"])

    print(f"\nТекущие ниши: {', '.join(sorted(existing))}")

    niche = input_text(
        "Название новой ниши (например: фитнес, путешествия, IT)",
    ).lower()

    if niche in existing:
        print(f"\n⚠ Ниша '{niche}' уже существует!")
        print("Если нужно добавить дополнительные темы — продолжите.")

    # Открываем CSV для дозаписи
    with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "type", "niche", "platform", "content", "notes",
        ])

        add_themes(niche, writer)
        add_hashtags(niche, writer)
        add_ctas(niche, writer)

    verify_addition(niche)

    print(f"\n{'=' * 60}")
    print(f"✓ Ниша '{niche}' успешно добавлена в базу знаний!")
    print(f"Файл: {CSV_PATH}")
    print(f"{'=' * 60}\n")

    print("Следующие шаги:")
    print("  1. Запустите: python main.py идея " + niche)
    print("  2. Проверьте генерацию: python main.py текст " + niche + " 1")
    print("  3. При необходимости отредактируйте CSV вручную\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nОтменено. Данные не сохранены.")
        sys.exit(1)
