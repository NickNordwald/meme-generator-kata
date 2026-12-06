"""Writes the F3 example memes next to this file.

Run: `uv run python docs/tickets/F3-beispiele/make_examples.py`
"""

from pathlib import Path

from PIL import Image

from meme_generator.rendering import render_caption

HERE = Path(__file__).parent
FIXTURES = HERE.parents[2] / "e2e" / "fixtures"
TEXT_150 = (
    "when the standup was supposed to take fifteen minutes but somebody brought up "
    "the database migration again and now it is lunch time and nobody decided"
)
WORD_60 = "Supercalifragilisticexpialidocious" + "x" * 26

EXAMPLES = {
    "t1-150-zeichen-400x400.jpg": ("gradient-400x400.jpg", TEXT_150, None),
    "t2-wort-60-zeichen-400x400.jpg": ("gradient-400x400.jpg", WORD_60, None),
    "kurz-oben-lang-unten-400x400.jpg": ("gradient-400x400.jpg", "one does not simply", TEXT_150),
    "kurz-oben-lang-unten-800x600.jpg": ("gradient-800x600.jpg", "one does not simply", TEXT_150),
    "beide-lang-800x600.jpg": ("gradient-800x600.jpg", TEXT_150, WORD_60 + " is not a real word"),
}

for name, (fixture, top, bottom) in EXAMPLES.items():
    with Image.open(FIXTURES / fixture) as source:
        render_caption(source.convert("RGB"), top, bottom).save(HERE / name, quality=90)
    print(HERE / name)
