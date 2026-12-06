"""F3 long Captions over HTTP: wrapped, shrunk, never cut off; 422 when it cannot fit."""

import io
from pathlib import Path
from typing import cast

import httpx
import pytest
from PIL import Image, ImageChops

SQUARE_JPEG = Path(__file__).parent / "fixtures" / "gradient-400x400.jpg"
JPEG_NOISE = 30
TEXT_150 = (
    "when the standup was supposed to take fifteen minutes but somebody brought up "
    "the database migration again and now it is lunch time and nobody decided"
)
WORD_60 = "Supercalifragilisticexpialidocious" + "x" * 26


@pytest.fixture
def square_jpeg() -> bytes:
    return SQUARE_JPEG.read_bytes()


def changed(before: Image.Image, after: Image.Image, box: tuple[int, int, int, int]) -> bool:
    diff = ImageChops.difference(before.convert("L").crop(box), after.convert("L").crop(box))
    # JPEG re-encoding shifts pixels slightly everywhere; text changes them a lot.
    _, strongest = cast(tuple[int, int], diff.getextrema())
    return strongest > JPEG_NOISE


def post(client: httpx.Client, jpeg: bytes, **captions: str) -> httpx.Response:
    return client.post("/memes", files={"image": ("a.jpg", jpeg, "image/jpeg")}, data=captions)


def assert_text_only_in_inner_top_quarter(source: bytes, response: httpx.Response) -> None:
    assert response.status_code == 200
    meme = Image.open(io.BytesIO(response.content))
    before = Image.open(io.BytesIO(source))
    width, height = meme.size
    edge = int(0.05 * width) - 2
    assert changed(before, meme, (0, 0, width, height // 4))
    assert not changed(before, meme, (0, 0, edge, height)), "text crosses the left edge"
    assert not changed(before, meme, (width - edge, 0, width, height)), "text crosses the right"
    assert not changed(before, meme, (0, height // 4 + 12, width, height))


def test_t1_150_characters_on_400x400_are_wrapped_inside_the_image(
    client: httpx.Client, square_jpeg: bytes
) -> None:
    assert len(TEXT_150) == 150
    response = post(client, square_jpeg, top_text=TEXT_150)
    assert_text_only_in_inner_top_quarter(square_jpeg, response)


def test_t2_single_60_character_word_on_400x400_is_broken_inside_the_image(
    client: httpx.Client, square_jpeg: bytes
) -> None:
    assert len(WORD_60) == 60
    response = post(client, square_jpeg, top_text=WORD_60)
    assert_text_only_in_inner_top_quarter(square_jpeg, response)


def test_caption_that_cannot_fit_is_422(client: httpx.Client, square_jpeg: bytes) -> None:
    response = post(client, square_jpeg, bottom_text=TEXT_150 * 4)
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "caption_too_long"
    assert body["message"]
