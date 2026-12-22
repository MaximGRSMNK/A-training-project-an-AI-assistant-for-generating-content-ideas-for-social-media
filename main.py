#!/usr/bin/env python3
"""CLI-интерфейс ИИ-ассистента для генерации контента в соцсетях."""

import argparse
import sys

from assistant import ContentAssistant
from examples import print_examples


WELCOME_MSG = """
╔══════════════════════════════════════════════════════════╗
║  ИИ-АССИСТЕНТ «Идея» — генерация контента для соцсетей   ║
╚══════════════════════════════════════════════════════════╝

Доступные сценарии:
  идея      — 5 идей для поста по нише
  текст     — черновик поста по номеру идеи
  хештеги   — подбор хештегов
  адаптируй — переделать пост под другую платформу
  ниши      — список доступных ниш
  примеры   — показать примеры сгенерированных постов
  помощь    — показать это сообщение

Примеры команд:
  > идея бьюти
  > идея образование
  > текст бьюти 2
  > хештеги еда VK
  > адаптируй "текст поста" Дзен
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="ИИ-ассистент «Идея» — генерация контента для соцсетей",
    )
    parser.add_argument(
        "scenario",
        nargs="?",
        default="help",
        choices=["идея", "текст", "хештеги", "адаптируй", "ниши", "примеры", "help"],
        help="Сценарий работы",
    )
    parser.add_argument("niche", nargs="?", help="Ниша (бьюти, еда, образование, услуги)")
    parser.add_argument(
        "idea_index_or_platform",
        nargs="?",
        help="Номер идеи (для «текст») или платформа (для «хештеги»)",
    )
    parser.add_argument(
        "platform",
        nargs="?",
        default="VK",
        help="Платформа: VK, Telegram, Дзен (по умолчанию VK)",
    )
    parser.add_argument(
        "--no-api",
        action="store_true",
        help="Работать без API GigaChat (только база знаний)",
    )
    return parser.parse_args()


def _run_interactive(assistant: ContentAssistant) -> None:
    """Интерактивный режим."""
    print(WELCOME_MSG)
    print("Режим: интерактивный (введите «помощь» для справки)\n")

    while True:
        try:
            user_input = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nДо свидания!\n")
            break

        if not user_input:
            continue

        parts = user_input.lower().split(maxsplit=2)
        scenario = parts[0] if parts else "help"
        niche = parts[1] if len(parts) > 1 else None
        rest = parts[2] if len(parts) > 2 else ""

        if scenario in ("идея", "текст", "хештеги", "ниши", "примеры", "помощь", "help"):
            _handle_command(assistant, scenario, niche, rest)
        elif scenario == "адаптируй":
            if not rest:
                print("Укажите текст для адаптации: адаптируй «ваш текст» платформа")
            else:
                target_platform = rest.split()[-1] if rest.split() else "VK"
                text = " ".join(rest.split()[:-1])
                result = assistant.adapt_post(text, target_platform, niche)
                print(f"\n{result}\n")
        else:
            print(f"Неизвестная команда: {scenario}. Введите «помощь».\n")


def _handle_command(
    assistant: ContentAssistant,
    scenario: str,
    niche: str | None,
    rest: str,
) -> None:
    """Обрабатывает одну команду."""
    if scenario == "помощь" or scenario == "help":
        print(WELCOME_MSG)
    elif scenario == "ниши":
        print(assistant.list_niches())
    elif scenario == "примеры":
        print_examples()
    elif scenario == "идея":
        if not niche:
            print("Укажите нишу: идея бьюти\n")
            return
        result = assistant.generate_ideas(niche, rest or "VK", use_api=not args.no_api)
        print(f"\n{result}\n")
    elif scenario == "текст":
        if not niche:
            print("Укажите нишу и номер идеи: текст бьюти 2\n")
            return
        idx = int(rest) if rest else 1
        result = assistant.generate_text(niche, idx, "VK", use_api=not args.no_api)
        print(f"\n{result}\n")
    elif scenario == "хештеги":
        if not niche:
            print("Укажите нишу: хештеги еда\n")
            return
        result = assistant.generate_hashtags(niche, rest or "VK")
        print(f"\n{result}\n")
    else:
        print(f"Неизвестная команда: {scenario}. Введите «помощь».\n")


if __name__ == "__main__":
    args = _parse_args()

    with ContentAssistant() as assistant:
        if args.scenario == "help":
            print(WELCOME_MSG)
        else:
            # Пакетный режим: одна команда
            niche = args.niche or "бьюти"
            raw = args.idea_index_or_platform or ""

            # Определяем: это номер идеи или платформа?
            is_index = raw.isdigit()
            if is_index:
                idx = int(raw)
                platform = args.platform or "VK"
            else:
                platform = raw or args.platform or "VK"
                idx = 1

            if args.scenario == "идея":
                result = assistant.generate_ideas(niche, platform, use_api=not args.no_api)
                print(result)
            elif args.scenario == "текст":
                result = assistant.generate_text(niche, idx, platform, use_api=not args.no_api)
                print(result)
            elif args.scenario == "хештеги":
                result = assistant.generate_hashtags(niche, platform)
                print(result)
            elif args.scenario == "ниши":
                print(assistant.list_niches())
            elif args.scenario == "примеры":
                print_examples()
            else:
                print(WELCOME_MSG)
