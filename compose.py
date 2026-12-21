"""Draw numbered boxes on screenshots and join them into before/after images. See README.md."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCALE = 2  # device pixel ratio of the screenshots
PAGE_LEFT, PAGE_TOP, PAGE_RIGHT = 86, 130, 1438  # default crop: page content without the side menu and header
GAP, BAR, OUTPUT_RATIO = 40, 90, 0.625
BARS = {"main": ("BEFORE (main)", "#667085"), "branch": ("AFTER (this branch)", "#067647")}


RED, HALO = (255, 59, 48), (0, 0, 0, 140)
BOLD_FONTS = [  # first one found wins: macOS, then Debian/Ubuntu (the Playwright image)
    ("/System/Library/Fonts/Helvetica.ttc", 1),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 0),
]


def bold_font(size):
    for path, index in BOLD_FONTS:
        if Path(path).exists():
            return ImageFont.truetype(path, size, index=index)
    return ImageFont.load_default(size)


def dashed_rectangle(draw, box, fill, width, dash):
    left, top, right, bottom = box
    for x in range(int(left), int(right), dash * 2):
        draw.line((x, top, min(x + dash, right), top), fill=fill, width=width)
        draw.line((x, bottom, min(x + dash, right), bottom), fill=fill, width=width)
    for y in range(int(top), int(bottom), dash * 2):
        draw.line((left, y, left, min(y + dash, bottom)), fill=fill, width=width)
        draw.line((right, y, right, min(y + dash, bottom)), fill=fill, width=width)


def draw_marks(image, marks, scale=SCALE):
    """Red box with a dark halo and a numbered dot at its top-left corner. Marks are in CSS px; dashed=True draws a hint."""
    image = image.convert("RGBA")
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    width, dot = 4 * scale, 28 * scale
    pad = 6 * scale + width / 2  # Pillow draws the outline inside the box; this centres it on the padded edge
    font = bold_font(18 * scale)
    for mark in marks:
        box = (mark["x"] * scale - pad, mark["y"] * scale - pad,
               (mark["x"] + mark["width"]) * scale + pad, (mark["y"] + mark["height"]) * scale + pad)
        if mark.get("dashed"):
            dashed_rectangle(draw, box, RED, width, 10 * scale)
        else:
            draw.rectangle(box, outline=HALO, width=width + 3)
            draw.rectangle(box, outline=RED, width=width)
        cx, cy = box[0], box[1]
        draw.ellipse((cx - dot / 2, cy - dot / 2, cx + dot / 2, cy + dot / 2), fill=RED)
        draw.text((cx, cy), str(mark["label"]), font=font, fill="white", anchor="mm")
    return Image.alpha_composite(image, layer).convert("RGB")


def without_overlap(boxes):
    boxes = [dict(b) for b in boxes]
    for a in boxes:
        for b in boxes:
            if a["y"] < b["y"] < a["y"] + a["height"]:
                a["height"] = min(a["height"], b["y"] - a["y"] - 16)
    return boxes


def side(folder, shot, name, boxes):
    key = f"{shot['name']}-{name}"
    marks = without_overlap(boxes.get(key, [])) if shot.get("mark", True) else []
    crop = shot.get("crop")
    if not crop:
        if not marks:
            sys.exit(f"{key}: add boxes or a crop")
        crop = [PAGE_LEFT, PAGE_TOP, PAGE_RIGHT, max(b["y"] + b["height"] for b in marks) + 36]
    image = draw_marks(Image.open(folder / f"{key}.png"), marks)
    left, top, right, bottom = [int(v * SCALE) for v in crop]
    return image.crop((left, top, min(right, image.width), min(bottom, image.height)))


def compose(folder, shot, boxes):
    images = [side(folder, shot, name, boxes) for name in shot["sides"]]
    height = max(i.height for i in images)
    canvas = Image.new("RGB", (sum(i.width for i in images) + GAP * (len(images) - 1), height + BAR), "#d0d5dd")
    draw = ImageDraw.Draw(canvas)
    font = bold_font(44)
    x = 0
    for name, image in zip(shot["sides"], images):
        title, color = BARS[name]
        draw.rectangle((x, 0, x + image.width, BAR), fill=color)
        draw.text((x + 30, 20), title, font=font, fill="white")
        canvas.paste("white", (x, BAR, x + image.width, BAR + height))
        canvas.paste(image, (x, BAR))
        x += image.width + GAP
    canvas = canvas.resize((int(canvas.width * OUTPUT_RATIO), int(canvas.height * OUTPUT_RATIO)), Image.LANCZOS)
    out = folder / "out" / f"{shot['name']}.png"
    out.parent.mkdir(exist_ok=True)
    canvas.save(out, optimize=True)
    print(out, canvas.size)


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: python3 compose.py <folder with the screenshots, boxes.json and shots.json> [name,name]")
    folder = Path(sys.argv[1]).resolve()
    boxes = json.loads((folder / "boxes.json").read_text())
    shots = json.loads((folder / "shots.json").read_text())
    if len(sys.argv) == 3:
        shots = [shot for shot in shots if shot["name"] in sys.argv[2].split(",")]
    for shot in shots:
        compose(folder, shot, boxes)


if __name__ == "__main__":
    main()
