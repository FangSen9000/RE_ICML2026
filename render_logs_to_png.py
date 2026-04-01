from __future__ import annotations

import re
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INPUT_DIR = Path(
    "/research/cbim/vast/sf895/code/StreamFlow/debug/rebuttal_anonymous/logs_by_mode"
)
OUTPUT_DIR = Path(
    "/research/cbim/vast/sf895/code/StreamFlow/debug/RE_ICML2026/src"
)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
]

BG = "#1e1e1e"
PANEL = "#252526"
FG = "#d4d4d4"
MUTED = "#858585"
TITLE = "#cccccc"
GREEN = "#4ec9b0"
BLUE = "#569cd6"
YELLOW = "#dcdcaa"
RED = "#f44747"
ORANGE = "#ce9178"
PURPLE = "#c586c0"


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def wrap_lines(lines: list[str], width: int) -> list[tuple[int, str]]:
    wrapped: list[tuple[int, str]] = []
    for index, line in enumerate(lines, start=1):
        if not line:
            wrapped.append((index, ""))
            continue
        pieces = textwrap.wrap(
            line,
            width=width,
            replace_whitespace=False,
            drop_whitespace=False,
            break_long_words=False,
            break_on_hyphens=False,
        )
        if not pieces:
            pieces = [""]
        for piece_index, piece in enumerate(pieces):
            wrapped.append((index if piece_index == 0 else -1, piece))
    return wrapped


def tokenize_line(line: str) -> list[tuple[str, str]]:
    if not line:
        return [("", FG)]

    if "Error Code" in line or "generation_failed" in line:
        return [(line, RED)]

    if "generation_done" in line and "ok=True" in line:
        return [(line, GREEN)]

    if "generation_done" in line and "ok=False" in line:
        return [(line, RED)]

    if line.startswith("[") and "] " in line:
        prefix, rest = line.split("] ", 1)
        prefix += "] "
        parts = [(prefix, BLUE)]
        rest_tokens = re.split(r"(\s+|\|)", rest)
        for token in rest_tokens:
            if token in {"", None}:
                continue
            color = FG
            if token in {"|"}:
                color = MUTED
            elif token.strip() in {"load_done", "compile_start", "compile_done", "generation_start"}:
                color = BLUE
            elif token.strip() in {"stream_prepare_start", "stream_prepare_done", "generation_setup"}:
                color = YELLOW
            elif token.strip() in {"generation_warmup_done", "generation_iterations_done"}:
                color = GREEN
            elif "compatibility_patch=True" in token or "ok=True" in token:
                color = GREEN
            elif "compatibility_patch=False" in token or "ok=False" in token:
                color = RED
            parts.append((token, color))
        return parts

    tokens = re.split(r"(\s+)", line)
    parts: list[tuple[str, str]] = []
    for token in tokens:
        color = FG
        if token.startswith("[I]") or token.startswith("[''][I]"):
            color = BLUE
        elif "enabled" in token or "true" in token.lower():
            color = GREEN
        elif token.startswith("anonymous/") or token.startswith("anonymous_repo/"):
            color = ORANGE
        elif token.endswith(":"):
            color = PURPLE
        parts.append((token, color))
    return parts


def draw_tokenized_text(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    segments: list[tuple[str, str]],
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> None:
    cursor_x = x
    for text, color in segments:
        if not text:
            continue
        draw.text((cursor_x, y), text, fill=color, font=font)
        bbox = draw.textbbox((cursor_x, y), text, font=font)
        cursor_x = bbox[2]


def render_log(log_path: Path, output_path: Path) -> None:
    font = load_font(20)
    title_font = load_font(24)

    raw_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    wrapped_lines = wrap_lines(raw_lines, width=92)

    dummy = Image.new("RGB", (10, 10), BG)
    draw = ImageDraw.Draw(dummy)

    line_height = draw.textbbox((0, 0), "Ag", font=font)[3] + 6
    title_height = draw.textbbox((0, 0), log_path.name, font=title_font)[3] + 12
    max_text_width = 0
    line_number_width = draw.textbbox((0, 0), f"{len(raw_lines):>3}", font=font)[2] + 28
    for _, line in wrapped_lines:
        bbox = draw.textbbox((0, 0), line or " ", font=font)
        max_text_width = max(max_text_width, bbox[2] - bbox[0])

    margin = 32
    width = min(max(1400, max_text_width + line_number_width + margin * 2), 2400)
    height = title_height + len(wrapped_lines) * line_height + margin * 2 + 18

    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((16, 16, width - 16, height - 16), radius=14, fill=BG, outline="#333333", width=2)
    draw.rectangle((16, 16, width - 16, 60), fill=PANEL)
    draw.ellipse((30, 29, 42, 41), fill="#ff5f56")
    draw.ellipse((50, 29, 62, 41), fill="#ffbd2e")
    draw.ellipse((70, 29, 82, 41), fill="#27c93f")
    draw.text((104, 26), log_path.name, fill=TITLE, font=title_font)

    y = 74
    for line_number, line in wrapped_lines:
        number_text = f"{line_number:>3}" if line_number > 0 else ""
        draw.text((margin, y), number_text, fill=MUTED, font=font)
        draw_tokenized_text(
            draw,
            margin + line_number_width,
            y,
            tokenize_line(line),
            font,
        )
        y += line_height

    image.save(output_path)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for log_path in sorted(INPUT_DIR.glob("*.log")):
        output_path = OUTPUT_DIR / f"{log_path.stem}.png"
        render_log(log_path, output_path)
        print(output_path.name)


if __name__ == "__main__":
    main()
