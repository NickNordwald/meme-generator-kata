"""Fitting a Caption: wrap at word boundaries, shrink until the block fits (F3)."""

import pytest

from meme_generator.fitting import (
    CaptionTooLong,
    fit_caption,
    initial_font_size,
    minimum_font_size,
    wrap,
)
from meme_generator.rendering import block_height, text_width

LONG_TEXT = (
    "when the standup was supposed to take fifteen minutes but somebody brought up "
    "the database migration again and now it is lunch time"
)  # 131 characters
TEXT_150 = LONG_TEXT + " and nobody decided"  # 150 characters
WORD_60 = "Supercalifragilisticexpialidocious" + "x" * 26


def fit(text: str, size: tuple[int, int]) -> tuple[int, list[str]]:
    return fit_caption(text, size, text_width, block_height)


# AK2: wrap at word boundaries at 90 % of the width


def test_wrap_keeps_short_text_on_one_line() -> None:
    assert wrap("hello world", lambda line: len(line) * 10.0, 200) == ["hello world"]


def test_wrap_breaks_at_word_boundaries_within_max_width() -> None:
    max_width = 0.9 * 400
    lines = wrap(LONG_TEXT, lambda line: text_width(line, 40), max_width)
    assert len(lines) >= 2
    assert all(text_width(line, 40) <= max_width for line in lines)
    assert " ".join(lines) == LONG_TEXT
    words = set(LONG_TEXT.split())
    assert all(word in words for line in lines for word in line.split())


def test_wrap_collapses_whitespace_between_words() -> None:
    assert wrap("a   b\nc", lambda line: len(line) * 10.0, 1000) == ["a b c"]


# AK5: a word wider than a line is broken character by character


def test_wrap_breaks_a_too_wide_word_character_by_character() -> None:
    max_width = 0.9 * 400
    lines = wrap(WORD_60, lambda line: text_width(line, 40), max_width)
    assert len(lines) >= 2
    assert all(text_width(line, 40) <= max_width for line in lines)
    assert "".join(lines) == WORD_60


def test_wrap_puts_words_after_a_broken_word_on_the_following_line() -> None:
    lines = wrap("abcdefgh ij", lambda line: len(line) * 10.0, 30)
    assert lines == ["abc", "def", "gh", "ij"]


def test_wrap_never_loops_on_a_character_wider_than_a_line() -> None:
    assert wrap("ab", lambda line: len(line) * 10.0, 5) == ["a", "b"]


# AK1: start at 1/10 of the height


@pytest.mark.parametrize(("height", "expected"), [(400, 40), (1000, 100)])
def test_initial_font_size_is_a_tenth_of_the_height(height: int, expected: int) -> None:
    assert initial_font_size(height) == expected


@pytest.mark.parametrize(("height", "expected"), [(400, 40), (1000, 100)])
def test_short_text_keeps_the_initial_size(height: int, expected: int) -> None:
    size, lines = fit("hello", (height, height))
    assert size == expected
    assert lines == ["hello"]


# AK3: shrink while the block is taller than 1/4 of the height


def test_long_text_shrinks_until_the_block_fits() -> None:
    size, lines = fit(LONG_TEXT, (400, 400))
    assert size < 40
    assert len(lines) >= 2
    assert block_height(lines, size) <= 0.25 * 400
    assert all(text_width(line, size) <= 0.9 * 400 for line in lines)


def test_top_and_bottom_are_fitted_independently() -> None:
    top_size, _ = fit("short", (400, 400))
    bottom_size, _ = fit(LONG_TEXT, (400, 400))
    assert top_size == 40
    assert bottom_size < 40


# AK4: lower bound 1/30 of the height, at least 14 px


@pytest.mark.parametrize(("height", "expected"), [(100, 14), (420, 14), (450, 15), (900, 30)])
def test_minimum_font_size(height: int, expected: int) -> None:
    assert minimum_font_size(height) == expected


def test_text_that_does_not_fit_at_minimum_size_raises() -> None:
    with pytest.raises(CaptionTooLong):
        fit(LONG_TEXT * 4, (400, 400))


def test_fitted_size_never_goes_below_the_minimum() -> None:
    size, _ = fit(TEXT_150, (900, 900))
    assert size >= minimum_font_size(900)


# Test cases T1 and T2 from the issue


def test_t1_150_characters_on_400x400_fit() -> None:
    assert len(TEXT_150) == 150
    size, lines = fit(TEXT_150, (400, 400))
    assert len(lines) >= 2
    assert " ".join(lines) == TEXT_150
    assert all(text_width(line, size) <= 0.9 * 400 for line in lines)
    assert block_height(lines, size) <= 0.25 * 400


def test_t2_single_60_character_word_on_400x400_fits() -> None:
    assert len(WORD_60) == 60
    size, lines = fit(WORD_60, (400, 400))
    assert len(lines) >= 2
    assert "".join(lines) == WORD_60
    assert all(text_width(line, size) <= 0.9 * 400 for line in lines)
    assert block_height(lines, size) <= 0.25 * 400
