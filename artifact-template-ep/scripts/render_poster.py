from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


SKILL_DIR = Path(__file__).resolve().parents[1]
ASSETS = SKILL_DIR / "assets"
DEFAULT_BACKGROUND = ASSETS / "layout-background.png"
DEFAULT_LOGO = ASSETS / "logo-original.png"
W = 1080

SERIF_CANDIDATES = [
    r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
    r"C:\Windows\Fonts\SourceHanSerifSC-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
]
SANS_CANDIDATES = [
    r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    r"C:\Windows\Fonts\SourceHanSansSC-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]
EMOJI_CANDIDATES = [
    r"C:\Windows\Fonts\seguiemj.ttf",
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    "/System/Library/Fonts/Apple Color Emoji.ttc",
]


def find_font(candidates, size, variation=None):
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            font = ImageFont.truetype(str(path), size)
            if variation:
                try:
                    font.set_variation_by_name(variation)
                except OSError:
                    pass
            return font
    raise RuntimeError(
        "Required Chinese font not found. Install Noto Serif CJK SC and "
        "Noto Sans CJK SC, or add their paths to scripts/render_poster.py."
    )


def load_fonts():
    fonts = {
        "ep": find_font(SERIF_CANDIDATES, 38),
        "guest": find_font(SERIF_CANDIDATES, 55),
        "header": find_font(SERIF_CANDIDATES, 76),
        "footer": find_font(SERIF_CANDIDATES, 30),
        "name": find_font(SANS_CANDIDATES, 38, "Regular"),
        "body": find_font(SANS_CANDIDATES, 42, "Regular"),
    }
    try:
        fonts["emoji"] = find_font(EMOJI_CANDIDATES, 40)
    except RuntimeError:
        fonts["emoji"] = fonts["body"]
    return fonts


def center_text(draw, y, text, font, fill, spacing=0):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * max(0, len(text) - 1)
    x = (W - total) / 2
    for ch, width in zip(text, widths):
        draw.text((round(x), y), ch, font=font, fill=fill)
        x += width + spacing


def fit_font(candidates, text, start_size, max_width, variation=None, minimum=24):
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for size in range(start_size, minimum - 1, -1):
        font = find_font(candidates, size, variation)
        if probe.textlength(text, font=font) <= max_width:
            return font
    return find_font(candidates, minimum, variation)


EMOJI = set("😂😱😘😭💗🤭🥹🥰😍")


def split_tokens(text):
    tokens = []
    index = 0
    while index < len(text):
        if text.startswith("❤️", index):
            tokens.append(("❤️", True))
            index += 2
        else:
            char = text[index]
            tokens.append((char, char in EMOJI))
            index += 1
    return tokens


def token_width(draw, token, fonts):
    text, is_emoji = token
    return draw.textlength(text, font=fonts["emoji"] if is_emoji else fonts["body"])


NO_LINE_START = set("，。！？；：、）】》」』”’…—～,.!?;:%％")
NO_LINE_END = set("（【《「『“‘")


def wrap_tokens(draw, text, max_width, fonts):
    lines = [{"tokens": [], "hard_end": False}]
    width = 0.0
    for token in split_tokens(text):
        if token[0] == "\n":
            lines[-1]["hard_end"] = True
            lines.append({"tokens": [], "hard_end": False})
            width = 0.0
            continue
        token_size = token_width(draw, token, fonts)
        if lines[-1]["tokens"] and width + token_size > max_width:
            lines.append({"tokens": [], "hard_end": False})
            width = 0.0
        lines[-1]["tokens"].append(token)
        width += token_size
    for index in range(1, len(lines)):
        while lines[index]["tokens"] and lines[index]["tokens"][0][0] in NO_LINE_START:
            lines[index - 1]["tokens"].append(lines[index]["tokens"].pop(0))
    for index in range(len(lines) - 1):
        while lines[index]["tokens"] and lines[index]["tokens"][-1][0] in NO_LINE_END:
            lines[index + 1]["tokens"].insert(0, lines[index]["tokens"].pop())
    return [line for line in lines if line["tokens"]]


def wrap_footer(draw, text, font, max_width=780):
    if draw.textlength(text, font=font) <= max_width:
        return [text]
    best = None
    for split_at in range(1, len(text)):
        left, right = text[:split_at].rstrip(), text[split_at:].lstrip()
        if not left or not right:
            continue
        widths = draw.textlength(left, font=font), draw.textlength(right, font=font)
        if max(widths) <= max_width:
            score = abs(widths[0] - widths[1])
            if best is None or score < best[0]:
                best = score, [left, right]
    if best is None:
        raise ValueError("title is too long for the two-line footer")
    return best[1]


def draw_token_line(draw, x, y, line, fill, fonts, justify_width=None):
    widths = [token_width(draw, token, fonts) for token in line]
    natural_width = sum(widths)
    extra_gap = 0.0
    if justify_width is not None and len(line) > 1 and natural_width < justify_width:
        extra_gap = (justify_width - natural_width) / (len(line) - 1)
    cursor = x
    for index, ((text, is_emoji), width) in enumerate(zip(line, widths)):
        font = fonts["emoji"] if is_emoji else fonts["body"]
        try:
            draw.text(
                (round(cursor), y - (1 if is_emoji else 0)),
                text,
                font=font,
                fill=fill,
                embedded_color=is_emoji,
            )
        except OSError:
            draw.text((round(cursor), y), text, font=fonts["body"], fill=fill)
        cursor += width + (extra_gap if index < len(line) - 1 else 0)


def jagged_polygon(x0, y0, x1, y1, step=22, jitter=5):
    points = []
    y = y0
    while y <= y1:
        points.append((x0 + random.randint(-jitter, jitter), y))
        y += step
    x = x0
    while x <= x1:
        points.append((x, y1 + random.randint(-jitter, jitter)))
        x += step
    y = y1
    while y >= y0:
        points.append((x1 + random.randint(-jitter, jitter), y))
        y -= step
    x = x1
    while x >= x0:
        points.append((x, y0 + random.randint(-jitter, jitter)))
        x -= step
    return points


def dashed_line(draw, y, fill):
    x = 148
    while x < 932:
        draw.line((x, y, min(x + 13, 932), y), fill=fill, width=2)
        x += 26


def remove_edge_background(src, threshold=246):
    src = src.convert("RGBA")
    pixels = src.load()
    width, height = src.size

    def is_background(x, y):
        red, green, blue, _ = pixels[x, y]
        return red >= threshold and green >= threshold and blue >= threshold

    queue, visited = deque(), set()
    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))
    while queue:
        x, y = queue.popleft()
        if (x, y) in visited or not is_background(x, y):
            continue
        visited.add((x, y))
        red, green, blue, _ = pixels[x, y]
        pixels[x, y] = (red, green, blue, 0)
        if x > 0:
            queue.append((x - 1, y))
        if x + 1 < width:
            queue.append((x + 1, y))
        if y > 0:
            queue.append((x, y - 1))
        if y + 1 < height:
            queue.append((x, y + 1))
    return src


def box(value, field):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError(f"{field} must be a four-number array")
    result = tuple(round(float(part)) for part in value)
    if result[2] <= result[0] or result[3] <= result[1]:
        raise ValueError(f"{field} has an invalid rectangle")
    return result


def point(value, field):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{field} must be a two-number array")
    return tuple(float(part) for part in value)


def contained_avatar(path, settings, container_size=160, visual_width=96):
    frame_box = box(settings.get("frame_box"), "avatar.frame_box")
    core_box = box(settings.get("core_box", settings.get("frame_box")), "avatar.core_box")
    source = Image.open(path).convert("RGBA").crop(frame_box)
    if settings.get("preserve_circle", False):
        mask = Image.new("L", source.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, source.width - 1, source.height - 1), fill=255)
        source.putalpha(mask)
    else:
        source = remove_edge_background(source)
    frame_x, frame_y, _, _ = frame_box
    badge_anchor, badge_center = settings.get("badge_anchor"), settings.get("badge_center")
    if badge_anchor is not None:
        badge_anchor = point(badge_anchor, "avatar.badge_anchor")
        badge_center = point(badge_center, "avatar.badge_center")
        scale = visual_width / 40
        paste_x = round(badge_anchor[0] - (badge_center[0] - frame_x) * scale)
        paste_y = round(badge_anchor[1] - (badge_center[1] - frame_y) * scale)
    else:
        core_x, core_y, core_right, core_bottom = core_box
        scale = visual_width / (core_right - core_x)
        core_height = (core_bottom - core_y) * scale
        paste_x = round((container_size - visual_width) / 2 - (core_x - frame_x) * scale)
        paste_y = round((container_size - core_height) / 2 - (core_y - frame_y) * scale)
    source = source.resize(
        (round(source.width * scale), round(source.height * scale)), Image.Resampling.LANCZOS
    )
    container = Image.new("RGBA", (container_size, container_size), (0, 0, 0, 0))
    container.alpha_composite(source, (paste_x, paste_y))
    return container


def sha256_rgba(image):
    return hashlib.sha256(image.tobytes()).hexdigest()


def normalize_episode(value):
    text = str(value).strip().upper().replace(" ", "")
    if re.fullmatch(r"\d+", text):
        return f"EP{text}"
    if re.fullmatch(r"EP\d+", text):
        return text
    raise ValueError("episode must look like EP29 or 29")


def resolve_source(manifest_dir, value):
    path = Path(value)
    return path if path.is_absolute() else manifest_dir / path


def validate_manifest(data, manifest_dir):
    for field in ("episode", "guest", "title", "comments"):
        if field not in data:
            raise ValueError(f"Missing required field: {field}")
    if not isinstance(data["comments"], list) or not data["comments"]:
        raise ValueError("comments must be a non-empty array")
    if len(data["comments"]) > 15:
        raise ValueError("At most 15 comments are supported")
    for index, comment in enumerate(data["comments"], 1):
        for field in ("source_file", "nickname", "text", "avatar"):
            if field not in comment:
                raise ValueError(f"comment {index} is missing {field}")
        source = resolve_source(manifest_dir, comment["source_file"])
        if not source.is_file():
            raise FileNotFoundError(f"comment {index} source not found: {source}")
        box(comment["avatar"].get("frame_box"), f"comment {index} avatar.frame_box")
        box(
            comment["avatar"].get("core_box", comment["avatar"].get("frame_box")),
            f"comment {index} avatar.core_box",
        )


def render(manifest_path, output_path):
    manifest_path = Path(manifest_path).resolve()
    manifest_dir = manifest_path.parent
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    validate_manifest(data, manifest_dir)
    episode = normalize_episode(data["episode"])
    guest, title = str(data["guest"]).strip(), str(data["title"]).strip()
    comments = data["comments"]
    random.seed(int(hashlib.sha256(episode.encode("utf-8")).hexdigest()[:8], 16))
    fonts = load_fonts()

    measure = ImageDraw.Draw(Image.new("RGB", (W, 200), "white"))
    body_x, body_width, line_height = 148, 784, 64
    content_top, gap_after = 620, 74
    layouts, cursor_y = [], content_top
    for index, comment in enumerate(comments, 1):
        lines = wrap_tokens(measure, str(comment["text"]), body_width, fonts)
        body_y = cursor_y + 156
        entry_bottom = body_y + len(lines) * line_height
        layouts.append(
            {"index": index, "top": cursor_y, "body_y": body_y, "lines": lines, "bottom": entry_bottom}
        )
        cursor_y = entry_bottom + gap_after

    footer_lines = wrap_footer(measure, title, fonts["footer"])
    sheet_top = 535
    sheet_bottom = layouts[-1]["bottom"] + (225 if len(footer_lines) > 1 else 175)
    footer_line_y = layouts[-1]["bottom"] + 57
    footer_text_y = footer_line_y + 31
    height = sheet_bottom + 130

    background_path = resolve_source(manifest_dir, data.get("background", str(DEFAULT_BACKGROUND)))
    logo_path = resolve_source(manifest_dir, data.get("logo", str(DEFAULT_LOGO)))
    if not background_path.is_file() or not logo_path.is_file():
        raise FileNotFoundError("Background or logo asset is missing")
    canvas = Image.open(background_path).convert("RGB").resize((W, height), Image.Resampling.LANCZOS).convert("RGBA")

    header = Image.new("RGBA", (W, 570), (0, 0, 0, 0))
    pixels = header.load()
    for y in range(header.height):
        ratio = y / max(1, header.height - 1)
        alpha = round(242 * (1 - ratio**3.1))
        for x in range(W):
            stripe = 6 * math.sin(x / 48.0) + 3 * math.sin(x / 17.0)
            pixels[x, y] = (56 + round(stripe), 45 + round(stripe * 0.7), 32, alpha)
    canvas.alpha_composite(header.filter(ImageFilter.GaussianBlur(0.7)), (0, 0))

    draw = ImageDraw.Draw(canvas)
    draw.line((58, 0, 58, height), fill=(91, 83, 57, 58), width=1)
    draw.line((W - 58, 0, W - 58, height), fill=(91, 83, 57, 58), width=1)
    draw.line((0, 548, W, 548), fill=(234, 222, 185, 70), width=1)

    logo_full = Image.open(logo_path).convert("RGBA")
    alpha_bbox = logo_full.getchannel("A").getbbox()
    if alpha_bbox is None:
        raise RuntimeError("Logo source has no visible pixels")
    logo = logo_full.crop(alpha_bbox)
    logo_x, logo_y = (W - logo.width) // 2, 82
    canvas.alpha_composite(logo, (logo_x, logo_y))

    cream, pale = (244, 236, 210, 255), (252, 247, 231, 255)
    guest_line = guest if guest.startswith("鲁豫 ×") else f"鲁豫 × {guest}"
    guest_font = fit_font(SERIF_CANDIDATES, guest_line, 55, 890, minimum=38)
    center_text(draw, 205, episode, fonts["ep"], cream, spacing=7)
    center_text(draw, 263, guest_line, guest_font, pale, spacing=2)
    center_text(draw, 350, "评论精选", fonts["header"], pale, spacing=9)
    draw.line((420, 458, 660, 458), fill=(224, 207, 162, 175), width=2)

    paper = jagged_polygon(92, sheet_top, 988, sheet_bottom)
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + 9, y + 15) for x, y in paper], fill=(48, 36, 20, 88))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    draw = ImageDraw.Draw(canvas)
    draw.polygon(paper, fill=(250, 247, 238, 255), outline=(222, 211, 183, 255))

    name_color, body_color = (255, 102, 153, 255), (32, 33, 33, 255)
    separator_color = (177, 157, 112, 135)
    for comment, layout in zip(comments, layouts):
        source = resolve_source(manifest_dir, comment["source_file"])
        canvas.alpha_composite(contained_avatar(source, comment["avatar"]), (132, layout["top"] - 16))
        draw = ImageDraw.Draw(canvas)
        name = str(comment["nickname"])
        name_font = fit_font(SANS_CANDIDATES, name, 38, 650, "Regular", minimum=28)
        name_bbox = draw.textbbox((0, 0), name, font=name_font)
        name_y = round(layout["top"] + 64 - (name_bbox[3] - name_bbox[1]) / 2 - name_bbox[1])
        draw.text((300, name_y), name, font=name_font, fill=name_color)

        y = layout["body_y"]
        for line_index, wrapped_line in enumerate(layout["lines"]):
            justify_width = body_width if line_index < len(layout["lines"]) - 1 and not wrapped_line["hard_end"] else None
            draw_token_line(
                draw, body_x, y, wrapped_line["tokens"], body_color, fonts, justify_width=justify_width
            )
            y += line_height
        if layout["index"] < len(comments):
            dashed_line(draw, layout["bottom"] + 35, separator_color)

    draw.line((406, footer_line_y, 674, footer_line_y), fill=(104, 101, 82, 100), width=1)
    for index, footer_line in enumerate(footer_lines):
        center_text(
            draw,
            footer_text_y + index * 43,
            footer_line,
            fonts["footer"],
            (108, 104, 84, 220),
            spacing=1,
        )

    output_path = Path(output_path).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, format="PNG", optimize=True)
    report = {
        "canvas": [W, height],
        "episode": episode,
        "guest": guest,
        "podcast_title": title,
        "footer_lines": footer_lines,
        "comment_count": len(comments),
        "body_font_px": 42,
        "body_line_height_px": 64,
        "logo_alpha_bbox": list(alpha_bbox),
        "logo_native_size": list(logo.size),
        "logo_placement": [logo_x, logo_y],
        "logo_source_rgba_sha256": sha256_rgba(logo),
        "logo_resized": False,
        "logo_filters_applied": False,
        "output_format": "PNG",
    }
    report_path = output_path.with_name(f"{output_path.stem}-verification.json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path, report_path, report


def main():
    parser = argparse.ArgumentParser(description="Render the 陈鲁豫·慢谈 EP comment poster")
    parser.add_argument("--manifest", required=True, help="UTF-8 JSON input manifest")
    parser.add_argument("--output", required=True, help="Output PNG path")
    args = parser.parse_args()
    output, report_path, report = render(args.manifest, args.output)
    print(output)
    print(report_path)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
