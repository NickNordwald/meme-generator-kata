from PIL import Image, ImageChops

from meme_generator.rendering import render_caption


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


LONG_TEXT = (
    "when the standup was supposed to take fifteen minutes but somebody brought up "
    "the database migration again and now it is lunch time and nobody decided"
)


def changed_box(before: Image.Image, after: Image.Image) -> tuple[int, int, int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox


def test_long_top_text_stays_inside_the_image_and_the_top_quarter() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    left, top, right, bottom = changed_box(source, render_caption(source, LONG_TEXT, None))
    assert left >= 0.05 * 400 - 1
    assert right <= 0.95 * 400 + 1
    margin = 400 // 40
    assert top >= margin
    assert bottom <= margin + 400 // 4


def test_long_bottom_text_stays_inside_the_image_and_the_bottom_quarter() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    left, top, right, bottom = changed_box(source, render_caption(source, None, LONG_TEXT))
    assert left >= 0.05 * 400 - 1
    assert right <= 0.95 * 400 + 1
    margin = 400 // 40
    assert bottom <= 400 - margin
    assert top >= 400 - margin - 400 // 4


def test_short_top_and_long_bottom_are_fitted_independently() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    both = render_caption(source, "hi", LONG_TEXT)
    only_top = render_caption(source, "hi", None)
    upper = (0, 0, 400, 200)
    assert ImageChops.difference(both.crop(upper), only_top.crop(upper)).getbbox() is None


def test_single_60_character_word_is_drawn_inside_the_image() -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    word = "Supercalifragilisticexpialidocious" + "x" * 26
    left, _, right, bottom = changed_box(source, render_caption(source, word, None))
    assert left >= 0.05 * 400 - 1
    assert right <= 0.95 * 400 + 1
    assert bottom <= 400 // 40 + 400 // 4
