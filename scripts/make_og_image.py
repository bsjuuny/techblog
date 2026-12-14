"""소셜/AI 카드용 기본 OG 이미지(1200x630)를 만든다.

`_config.yml`의 `og_image`가 가리키는 파일을 생성한다. 글마다 대표 이미지가 없는
블로그라서, 공유·인용될 때 쓰일 기본 카드 한 장이 필요하다. 제목·부제를 바꿀 일이
있으면 아래 상수만 고쳐서 다시 실행하면 된다.

실행: python scripts/make_og_image.py

글꼴은 Windows의 Segoe UI, Linux의 DejaVu Sans를 순서대로 사용합니다.
공유 카드의 문구는 영문으로 표시합니다.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "images" / "og-default.png"
SIZE = (1200, 630)
BG = "#0d1117"
ACCENT = "#58a6ff"
TITLE = "David Baek"
SUBTITLE = ("Senior Software Engineer &", "Independent AI Product Builder")
TAGLINE = "Discover. Build. Verify. Improve."
FOOTER = "bsjuuny.github.io/techblog"

FONT_BOLD = ("C:/Windows/Fonts/segoeuib.ttf", "DejaVuSans-Bold.ttf")
FONT_REGULAR = ("C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf")


def _font(paths: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    raise RuntimeError("No supported font found (Segoe UI or DejaVu Sans)")

def main() -> None:
    image = Image.new("RGB", SIZE, BG)
    draw = ImageDraw.Draw(image)

    draw.rectangle([(0, 0), (SIZE[0], 10)], fill=ACCENT)
    draw.rectangle([(80, 156), (86, 398)], fill=ACCENT)

    def label(x, y, value, font, color):
        box = draw.textbbox((x, y), value, font=font)
        if box[2] > SIZE[0] - 70 or box[3] > SIZE[1] - 30:
            raise ValueError(f"OG text outside safe area: {value}")
        draw.text((x, y), value, font=font, fill=color)

    label(120, 100, "DAVID BAEK DEV NOTES", _font(FONT_BOLD, 22), ACCENT)
    label(120, 164, TITLE, _font(FONT_BOLD, 80), "#e6edf3")
    for i, line in enumerate(SUBTITLE):
        label(120, 282 + i * 49, line, _font(FONT_REGULAR, 38), "#c9d1d9")
    label(120, 430, TAGLINE, _font(FONT_BOLD, 27), ACCENT)
    label(120, 546, FOOTER, _font(FONT_REGULAR, 26), "#8b949e")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT_PATH, optimize=True)
    print(f"[OG] 생성: {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
