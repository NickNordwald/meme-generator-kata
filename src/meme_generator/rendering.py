"""Rendering: draw the Caption on one frame."""

from collections.abc import Sequence
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import CaptionTooLong, fit_caption, initial_font_size, stroke_width

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
FILL = "white"
OUTLINE = "black"
_MEASURE = ImageDraw.Draw(Image.new("L", (1, 1)))


@cache
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font(initial_font_size(1000))


def line_spacing(size: int) -> int:
    return max(2, size // 10)


def text_width(line: str, size: int) -> float:
    """Width of one line as drawn: upper case, with outline."""
    left, _, right, _ = _font(size).getbbox(line.upper(), stroke_width=stroke_width(size))
    return right - left


def block_height(lines: Sequence[str], size: int) -> float:
    """Height of the drawn block, measured from the anchor at its top to its lowest pixel."""
    _, _, _, bottom = _MEASURE.multiline_textbbox(
        (0, 0),
        "\n".join(lines).upper(),
        font=_font(size),
        anchor="ma",
        align="center",
        spacing=line_spacing(size),
        stroke_width=stroke_width(size),
    )
    return bottom


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Top and bottom text are fitted independently. Raises CaptionTooLong if one does not fit.
    """
    meme = frame.copy()
    width, height = meme.size
    margin = max(4, height // 40)
    draw = ImageDraw.Draw(meme)

    def write(label: str, text: str, y: float, anchor: str) -> None:
        try:
            size, lines = fit_caption(text, meme.size, text_width, block_height)
        except CaptionTooLong as too_long:
            raise CaptionTooLong(f"{label}: {too_long}") from too_long
        draw.multiline_text(
            (width / 2, y),
            "\n".join(lines).upper(),
            anchor=anchor,
            align="center",
            spacing=line_spacing(size),
            font=_font(size),
            fill=FILL,
            stroke_width=stroke_width(size),
            stroke_fill=OUTLINE,
        )

    if top_text:
        write("Top text", top_text, margin, "ma")
    if bottom_text:
        write("Bottom text", bottom_text, height - margin, "md")
    return meme
