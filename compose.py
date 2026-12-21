"""Draw numbered boxes on screenshots and join them into before/after images. See README.md."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
MARK = HERE / "marker" / "mark"
SCALE = 2  # device pixel ratio of the screenshots
PAGE_LEFT, PAGE_TOP, PAGE_RIGHT = 86, 130, 1438  # default crop: page content without the side menu and header
GAP, BAR, OUTPUT_RATIO = 40, 90, 0.625
BARS = {"main": ("BEFORE (main)", "#667085"), "branch": ("AFTER (this branch)", "#067647")}


def build_marker():
    sources = [HERE / "marker" / "main.swift", HERE / "marker" / "Ink.swift"]
    if not MARK.exists() or any(s.stat().st_mtime > MARK.stat().st_mtime for s in sources):
        subprocess.run(["swiftc", "-o", MARK, *sources], check=True)


def without_overlap(boxes):
    boxes = [dict(b) for b in boxes]
    for a in boxes:
        for b in boxes:
            if a["y"] < b["y"] < a["y"] + a["height"]:
                a["height"] = min(a["height"], b["y"] - a["y"] - 16)
    return boxes


def side(folder, shot, name, boxes, tmp):
    key = f"{shot['name']}-{name}"
    marks = without_overlap(boxes.get(key, [])) if shot.get("mark", True) else []
    crop = shot.get("crop")
    if not crop:
        if not marks:
            sys.exit(f"{key}: add boxes or a crop")
        crop = [PAGE_LEFT, PAGE_TOP, PAGE_RIGHT, max(b["y"] + b["height"] for b in marks) + 36]
    args = [f"{b['label']},{b['x']},{b['y']},{b['width']},{b['height']}" for b in marks]
    marked = Path(tmp) / f"{key}.png"
    subprocess.run([MARK, folder / f"{key}.png", marked, str(SCALE), *args], check=True)
    image = Image.open(marked).convert("RGB")
    left, top, right, bottom = [int(v * SCALE) for v in crop]
    return image.crop((left, top, min(right, image.width), min(bottom, image.height)))


def compose(folder, shot, boxes, tmp):
    images = [side(folder, shot, name, boxes, tmp) for name in shot["sides"]]
    height = max(i.height for i in images)
    canvas = Image.new("RGB", (sum(i.width for i in images) + GAP * (len(images) - 1), height + BAR), "#d0d5dd")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44, index=1)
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
    build_marker()
    with tempfile.TemporaryDirectory() as tmp:
        for shot in shots:
            compose(folder, shot, boxes, tmp)


if __name__ == "__main__":
    main()
