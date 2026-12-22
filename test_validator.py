"""Unit-тесты для validator.py."""

import pytest

from validator import (
    ValidationError,
    validate_niche,
    validate_platform,
    validate_idea_index,
    validate_text_length,
    validate_scenario,
    is_exit_command,
    parse_command,
    format_niche_display,
    suggest_similar_niche,
)


class TestValidateNiche:
    """Тесты валидации ниши."""

    def test_valid_niche_beauty(self):
        assert validate_niche("бьюти") == "бьюти"

    def test_valid_niche_food(self):
        assert validate_niche("еда") == "еда"

    def test_valid_niche_education(self):
        assert validate_niche("образование") == "образование"

    def test_valid_niche_services(self):
        assert validate_niche("услуги") == "услуги"

    def test_niche_uppercase(self):
        assert validate_niche("БЬЮТИ") == "бьюти"

    def test_niche_with_spaces(self):
        assert validate_niche("  еда  ") == "еда"

    def test_invalid_niche(self):
        with pytest.raises(ValidationError):
            validate_niche("неизвестная")

    def test_empty_niche(self):
        with pytest.raises(ValidationError):
            validate_niche("")


class TestValidatePlatform:
    """Тесты валидации платформы."""

    def test_vk(self):
        assert validate_platform("VK") == "VK"

    def test_telegram(self):
        assert validate_platform("Telegram") == "Telegram"

    def test_dzen(self):
        assert validate_platform("Дзен") == "Дзен"

    def test_default_platform(self):
        assert validate_platform("") == "VK"
        assert validate_platform(None) == "VK"


class TestValidateIdeaIndex:
    """Тесты валидации номера идеи."""

    def test_valid_index(self):
        assert validate_idea_index("1", 5) == 1

    def test_valid_index_middle(self):
        assert validate_idea_index("3", 5) == 3

    def test_default_index(self):
        assert validate_idea_index("", 5) == 1
        assert validate_idea_index(None, 5) == 1

    def test_index_too_low(self):
        with pytest.raises(ValidationError):
            validate_idea_index("0", 5)

    def test_index_too_high(self):
        with pytest.raises(ValidationError):
            validate_idea_index("6", 5)

    def test_non_numeric(self):
        with pytest.raises(ValidationError):
            validate_idea_index("abc", 5)


class TestValidateTextLength:
    """Тесты валидации длины текста."""

    def test_normal_text(self):
        text = "Это нормальный текст для поста"
        assert validate_text_length(text) == text

    def test_empty_text(self):
        with pytest.raises(ValidationError):
            validate_text_length("")

    def test_too_short(self):
        with pytest.raises(ValidationError):
            validate_text_length("Кор")

    def test_too_long(self):
        long_text = "a" * 5001
        with pytest.raises(ValidationError):
            validate_text_length(long_text)


class TestValidateScenario:
    """Тесты валидации сценария."""

    def test_valid_scenarios(self):
        for scenario in ["идея", "текст", "хештеги", "ниши", "примеры", "помощь"]:
            assert validate_scenario(scenario) == scenario

    def test_invalid_scenario(self):
        with pytest.raises(ValidationError):
            validate_scenario("неизвестная")

    def test_empty_scenario(self):
        assert validate_scenario("") == "помощь"


class TestIsExitCommand:
    """Тесты проверки команд выхода."""

    def test_q(self):
        assert is_exit_command("q")

    def test_quit(self):
        assert is_exit_command("quit")

    def test_exit(self):
        assert is_exit_command("exit")

    def test_exit_russian(self):
        assert is_exit_command("выход")

    def test_zero(self):
        assert is_exit_command("0")

    def test_not_exit(self):
        assert not is_exit_command("идея")
        assert not is_exit_command("помощь")


class TestParseCommand:
    """Тесты парсинга команд."""

    def test_simple_command(self):
        scenario, args = parse_command("идея")
        assert scenario == "идея"
        assert args == []

    def test_command_with_args(self):
        scenario, args = parse_command("идея бьюти")
        assert scenario == "идея"
        assert args == ["бьюти"]

    def test_command_with_multiple_args(self):
        scenario, args = parse_command("текст бьюти 2")
        assert scenario == "текст"
        assert args == ["бьюти", "2"]

    def test_empty_command(self):
        scenario, args = parse_command("")
        assert scenario == "помощь"
        assert args == []


class TestFormatNicheDisplay:
    """Тесты форматирования ниш."""

    def test_beauty(self):
        assert format_niche_display("бьюти") == "Бьюти (красота и уход)"

    def test_food(self):
        assert format_niche_display("еда") == "Еда (рецепты и кулинария)"

    def test_unknown(self):
        assert format_niche_display("неизвестная") == "Неизвестная"


class TestSuggestSimilarNiche:
    """Тесты предложения похожих ниш."""

    def test_suggest_kosmetic(self):
        assert suggest_similar_niche("косметик") == "бьюти"

    def test_suggest_recipe(self):
        assert suggest_similar_niche("рецепт") == "еда"

    def test_suggest_course(self):
        assert suggest_similar_niche("курс") == "образование"

    def test_suggest_repair(self):
        assert suggest_similar_niche("ремонт") == "услуги"

    def test_no_suggestion(self):
        assert suggest_similar_niche("слон") is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
