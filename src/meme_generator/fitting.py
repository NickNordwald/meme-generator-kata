"""Caption fitting: font size, outline width, wrapping and shrinking.

Independent of the font file: callers pass functions that measure text.
"""

from collections.abc import Callable, Sequence

MAX_WIDTH_RATIO = 0.9
MAX_BLOCK_HEIGHT_RATIO = 0.25

# Width of one line at a given font size.
TextWidth = Callable[[str, int], float]
# Height of a block of lines at a given font size.
BlockHeight = Callable[[Sequence[str], int], float]


class CaptionTooLong(Exception):
    """The text does not fit even at the minimum font size."""


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def minimum_font_size(image_height: int) -> int:
    return max(14, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def _break_word(word: str, width: Callable[[str], float], max_width: float) -> list[str]:
    """Split a word that is wider than a line into pieces; no character is dropped."""
    pieces: list[str] = []
    piece = ""
    for char in word:
        if piece and width(piece + char) > max_width:
            pieces.append(piece)
            piece = char
        else:
            piece += char
    pieces.append(piece)
    return pieces


def wrap(text: str, width: Callable[[str], float], max_width: float) -> list[str]:
    """Wrap at word boundaries so that each line is at most `max_width` wide.

    A word wider than a line is broken character by character instead of being cut off.
    """
    lines: list[str] = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}" if line else word
        if width(candidate) <= max_width:
            line = candidate
            continue
        if line:
            lines.append(line)
        if width(word) <= max_width:
            line = word
        else:
            *full, line = _break_word(word, width, max_width)
            lines.extend(full)
    if line:
        lines.append(line)
    return lines


def fit_caption(
    text: str,
    image_size: tuple[int, int],
    text_width: TextWidth,
    block_height: BlockHeight,
) -> tuple[int, list[str]]:
    """Largest font size from 1/10 down to the minimum at which the wrapped block fits.

    Raises CaptionTooLong if the block is still taller than 1/4 of the image
    at the minimum size.
    """
    image_width, image_height = image_size
    max_width = MAX_WIDTH_RATIO * image_width
    max_height = MAX_BLOCK_HEIGHT_RATIO * image_height
    smallest = minimum_font_size(image_height)
    for size in range(initial_font_size(image_height), smallest - 1, -1):

        def width(line: str, size: int = size) -> float:
            return text_width(line, size)

        lines = wrap(text, width, max_width)
        if block_height(lines, size) <= max_height:
            return size, lines
    raise CaptionTooLong(
        f"The caption does not fit on the image even at {smallest} px. Shorten the text."
    )
