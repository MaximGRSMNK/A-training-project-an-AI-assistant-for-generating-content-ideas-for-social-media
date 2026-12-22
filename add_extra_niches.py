"""Добавление дополнительных ниш в базу знаний."""

import csv
import sys
import io
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CSV_PATH = Path(__file__).parent / "content_assistant_knowledge.csv"

# Новые ниши с темами, хештегами и CTA
NEW_NICHES = {
    "фитнес": {
        "themes": [
            ("План на 7 дней: как начать заниматься дома", "Еженедельный план с задачами"),
            ("Разбор ошибок: 5 ошибок при тренировках", "Чек-лист с исправлениями"),
            ("Как выбрать фитнес-план: гид по форматам", "Пошаговый гид с критериями"),
            ("Закулисье: как проходит день тренера", "Эксклюзив за кулисами"),
            ("Цена вопроса: сколько стоит абонемент", "Разбор расходов по категориям"),
        ],
        "hashtags": {
            "VK": "#фитнес #тренировка #спорт #здоровье #фитнесплан #спортдома",
            "Telegram": "Фитнес / Тренировка / Спорт / Здоровье",
        },
        "ctas": [
            ("Отправьте тому, кто говорит 'начну с понедельника'", "План на 7 дней"),
            ("Напишите свой результат через неделю — разберём", "Разбор ошибок"),
            ("Сохраните тренировку и попробуйте завтра", "Гид / Пошаговая инструкция"),
        ],
    },
    "путешествия": {
        "themes": [
            ("План на 7 дней: маршрут по Европе за бюджет", "Еженедельный план с задачами"),
            ("Разбор ошибок: 5 ошибок при планировании поездки", "Чек-лист с исправлениями"),
            ("Как выбрать направление: гид по сезонам", "Пошаговый гид с критериями"),
            ("Закулисье: как турагентство собирает тур", "Эксклюзив за кулисами"),
            ("Цена вопроса: из чего складывается стоимость тура", "Разбор расходов по категориям"),
        ],
        "hashtags": {
            "VK": "#путешествия #туризм #отдых #маршрут #путешествие #турист",
            "Telegram": "Путешествия / Туризм / Отдых / Маршрут",
        },
        "ctas": [
            ("Сохраните маршрут и отправьте попутникам", "План на 7 дней"),
            ("Напишите куда хотите — подберём маршрут", "Разбор ошибок"),
            ("Поделитесь своим опытом в комментариях", "Гид / Пошаговая инструкция"),
        ],
    },
}


def add_niche_to_csv(niche: str, data: dict) -> None:
    """Добавляет нишу в CSV файл."""
    with open(CSV_PATH, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "type", "niche", "platform", "content", "notes",
        ])

        # Добавляем темы
        for content, notes in data["themes"]:
            writer.writerow({
                "type": "theme",
                "niche": niche,
                "platform": "general",
                "content": content,
                "notes": notes,
            })

        # Добавляем хештеги
        for platform, tags in data["hashtags"].items():
            notes = "2+4: рубрика + общие" if platform == "VK" else "3-4 рубрикатора"
            writer.writerow({
                "type": "hashtag",
                "niche": niche,
                "platform": platform,
                "content": tags,
                "notes": notes,
            })

        # Добавляем CTA
        for content, notes in data["ctas"]:
            writer.writerow({
                "type": "cta",
                "niche": niche,
                "platform": "general",
                "content": content,
                "notes": notes,
            })


def main():
    """Основной поток добавления ниш."""
    print("\nДобавление новых ниш в базу знаний...")
    print(f"Файл: {CSV_PATH}\n")

    for niche, data in NEW_NICHES.items():
        print(f"Добавляю нишу '{niche}':")
        print(f"  Темы: {len(data['themes'])}")
        print(f"  Хештеги: {len(data['hashtags'])}")
        print(f"  CTA: {len(data['ctas'])}")

        add_niche_to_csv(niche, data)
        print(f"  ✓ Ниша '{niche}' добавлена\n")

    # Подсчёт итогов
    total_rows = 0
    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for _ in reader:
            total_rows += 1

    print(f"{'=' * 60}")
    print(f"✓ Готово! Всего записей в базе: {total_rows}")
    print(f"Добавлено ниш: {', '.join(NEW_NICHES.keys())}")
    print(f"{'=' * 60}\n")

    print("Проверка:")
    print("  python main.py идея фитнес")
    print("  python main.py идея путешествия")
    print()


if __name__ == "__main__":
    main()
