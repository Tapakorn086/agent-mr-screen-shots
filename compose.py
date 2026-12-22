"""Draw numbered boxes on screenshots and join them into before/after images. See README.md."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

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


THAI_FONTS = [
    ("/System/Library/Fonts/Supplemental/Thonburi.ttc", 0),
    ("/System/Library/Fonts/Supplemental/Tahoma.ttf", 0),
    ("/usr/share/fonts/truetype/tlwg/Loma.ttf", 0),
    ("/usr/share/fonts/opentype/tlwg/Loma.otf", 0),
    ("/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf", 0),
]


def font_from(candidates, size):
    for path, index in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size, index=index)
    return ImageFont.load_default(size)


def wrapped(draw, text, font, width):
    """Break text into lines that fit width; Thai has no spaces, so break by character when needed."""
    lines, line = [], ""
    for char in text:
        if draw.textlength(line + char, font=font) > width and line:
            cut = line.rfind(" ")
            lines.append(line[:cut] if cut > 0 else line)
            line = (line[cut + 1:] if cut > 0 else "") + char
        else:
            line += char
    return lines + [line] if line else lines


def notes_of(shot, boxes):
    notes = {}
    for side in shot["sides"]:
        for box in boxes.get(f"{shot['name']}-{side}", []):
            if box.get("note"):
                notes.setdefault(box["label"], box["note"])
    return sorted(notes.items(), key=lambda item: int(item[0]) if item[0].isdigit() else 0)


def with_notes(canvas, notes):
    """Add 'N. note' lines under the image, one per numbered box that has a note."""
    if not notes:
        return canvas
    font, pad, leading = font_from(THAI_FONTS, 40), 40, 58
    draw = ImageDraw.Draw(canvas)
    lines = [line for label, note in notes for line in wrapped(draw, f"{label}. {note}", font, canvas.width - 2 * pad)]
    out = Image.new("RGB", (canvas.width, canvas.height + pad * 2 + leading * len(lines)), "white")
    out.paste(canvas, (0, 0))
    draw = ImageDraw.Draw(out)
    for i, line in enumerate(lines):
        draw.text((pad, canvas.height + pad + i * leading), line, font=font, fill="#1d2939")
    return out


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


CELL = 8  # CSS px; differences closer than this join into one region
MIN_SIDE = 4  # CSS px; smaller differences are anti-aliasing


def diff_regions(before, after, scale=SCALE):
    """Boxes (CSS px) around the places where two screenshots differ, top to bottom."""
    width, height = min(before.width, after.width), min(before.height, after.height)
    crop = (0, 0, width, height)
    mask = ImageChops.difference(before.convert("RGB").crop(crop), after.convert("RGB").crop(crop)).convert("L").point(lambda v: 255 if v > 24 else 0)
    cell = CELL * scale
    cols, rows = -(-width // cell), -(-height // cell)
    grid = mask.resize((cols, rows), Image.BOX)
    hot = {(x, y) for y in range(rows) for x in range(cols) if grid.getpixel((x, y)) > 0}
    regions = []
    while hot:
        stack, cells = [hot.pop()], []
        while stack:
            x, y = stack.pop()
            cells.append((x, y))
            for nx in (x - 1, x, x + 1):
                for ny in (y - 1, y, y + 1):
                    if (nx, ny) in hot:
                        hot.remove((nx, ny))
                        stack.append((nx, ny))
        xs, ys = [c[0] for c in cells], [c[1] for c in cells]
        box = mask.crop((min(xs) * cell, min(ys) * cell, (max(xs) + 1) * cell, (max(ys) + 1) * cell)).getbbox()
        if not box:
            continue
        left, top = min(xs) * cell + box[0], min(ys) * cell + box[1]
        w, h = (box[2] - box[0]) / scale, (box[3] - box[1]) / scale
        if w >= MIN_SIDE and h >= MIN_SIDE:
            regions.append({"x": left / scale, "y": top / scale, "width": w, "height": h})
    return sorted(regions, key=lambda r: (r["y"], r["x"]))


def inside_any(region, marks, slack=12):
    """A difference that touches a box (within slack CSS px) is already pointed at."""
    return any(region["x"] < m["x"] + m["width"] + slack and m["x"] - slack < region["x"] + region["width"]
               and region["y"] < m["y"] + m["height"] + slack and m["y"] - slack < region["y"] + region["height"] for m in marks)


HINT_GAP = 32  # CSS px; changes without a box closer than this share one dashed box


def merged(regions, gap=HINT_GAP):
    """Join regions that lie within gap CSS px of each other, so hints do not pile up on one spot."""
    regions = [dict(r) for r in regions]
    joined = True
    while joined:
        joined = False
        for i, a in enumerate(regions):
            for b in regions[i + 1:]:
                if inside_any(a, [b], slack=gap):
                    right, bottom = max(a["x"] + a["width"], b["x"] + b["width"]), max(a["y"] + a["height"], b["y"] + b["height"])
                    a["x"], a["y"] = min(a["x"], b["x"]), min(a["y"], b["y"])
                    a["width"], a["height"] = right - a["x"], bottom - a["y"]
                    regions.remove(b)
                    joined = True
                    break
            if joined:
                break
    return sorted(regions, key=lambda r: (r["y"], r["x"]))


def auto_marks(folder, shot, boxes):
    """Fill boxes from the pixel difference (marks: "auto"), or add dashed boxes where a difference has no box."""
    if shot.get("mark", True) is False or shot.get("data") or sorted(shot["sides"]) != ["branch", "main"]:
        return
    name = shot["name"]
    before, after = (Image.open(folder / f"{name}-{side}.png") for side in ("main", "branch"))
    if before.size != after.size:
        print(f"WARNING {name}: the two screenshots differ in size; compared only where they overlap")
    regions = diff_regions(before, after)
    page = min(before.width, after.width) * min(before.height, after.height) / SCALE**2
    if any(r["width"] * r["height"] > page / 2 for r in regions):
        print(f"WARNING {name}: more than half the page differs (did the content move?); no boxes added")
        return
    if shot.get("auto"):
        marks = [{**r, "label": str(i)} for i, r in enumerate(regions, 1)]
        boxes[f"{name}-main"], boxes[f"{name}-branch"] = marks, [dict(m) for m in marks]
        return
    marked = boxes.get(f"{name}-branch", []) + boxes.get(f"{name}-main", [])
    missed = merged([r for r in regions if not inside_any(r, marked)])
    if missed:
        print(f"WARNING {name}: {len(missed)} change(s) without a box; drawn dashed with ?")
        boxes[f"{name}-branch"] = boxes.get(f"{name}-branch", []) + [{**r, "label": "?", "dashed": True} for r in missed]


def side(folder, shot, name, boxes):
    key = f"{shot['name']}-{name}"
    marks = without_overlap(boxes.get(key, [])) if shot.get("mark", True) else []
    crop = shot.get("crop")
    if not crop:
        if not marks:
            sys.exit(f"{key}: add boxes or a crop")
        bottom = max(b["y"] + b["height"] for b in marks) + 36
        width = shot.get("width", 1440)
        crop = [PAGE_LEFT, PAGE_TOP, PAGE_RIGHT, bottom] if width >= 1280 else [0, 0, width, bottom]  # small screens: no side menu to cut
    image = draw_marks(Image.open(folder / f"{key}.png"), marks)
    left, top, right, bottom = [int(v * SCALE) for v in crop]
    return image.crop((left, top, min(right, image.width), min(bottom, image.height)))


def compose(folder, shot, boxes):
    auto_marks(folder, shot, boxes)
    images = [side(folder, shot, name, boxes) for name in shot["sides"]]
    height = max(i.height for i in images)
    canvas = Image.new("RGB", (sum(i.width for i in images) + GAP * (len(images) - 1), height + BAR), "#d0d5dd")
    draw = ImageDraw.Draw(canvas)
    font = font_from([("/System/Library/Fonts/Supplemental/Thonburi.ttc", 1), *THAI_FONTS], 44) if shot.get("step") else bold_font(44)
    x = 0
    for name, image in zip(shot["sides"], images):
        title, color = BARS[name]
        if shot.get("step"):
            title = f"{title}  ·  {shot['name'].rsplit('-', 1)[1]}. {shot['step']}"
        draw.rectangle((x, 0, x + image.width, BAR), fill=color)
        draw.text((x + 30, 20), title, font=font, fill="white")
        canvas.paste("white", (x, BAR, x + image.width, BAR + height))
        canvas.paste(image, (x, BAR))
        x += image.width + GAP
    canvas = with_notes(canvas, notes_of(shot, boxes))
    canvas = canvas.resize((int(canvas.width * OUTPUT_RATIO), int(canvas.height * OUTPUT_RATIO)), Image.LANCZOS)
    out = folder / "out" / f"{shot['name']}.png"
    out.parent.mkdir(exist_ok=True)
    canvas.save(out, optimize=True)
    print(out, canvas.size)
    return out


def flow_gif(folder, name, frames, ms=1600):
    """Join the step images of a flow into one GIF, padded to the largest frame."""
    images = [Image.open(frame).convert("RGB") for frame in frames]
    size = (max(i.width for i in images), max(i.height for i in images))
    padded = []
    for image in images:
        frame = Image.new("RGB", size, "white")
        frame.paste(image, (0, 0))
        padded.append(frame.quantize(colors=256, method=Image.Quantize.MEDIANCUT))
    out = folder / "out" / f"{name}.gif"
    padded[0].save(out, save_all=True, append_images=padded[1:], duration=ms, loop=0, optimize=True)
    print(out, size)
    return out


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: python3 compose.py <folder with the screenshots, boxes.json and shots.json> [name,name]")
    folder = Path(sys.argv[1]).resolve()
    boxes = json.loads((folder / "boxes.json").read_text())
    shots = json.loads((folder / "shots.json").read_text())
    if len(sys.argv) == 3:
        asked = sys.argv[2].split(",")
        shots = [shot for shot in shots if shot["name"] in asked or shot["name"].rsplit("-", 1)[0] in asked]
    flows = {}
    for shot in shots:
        out = compose(folder, shot, boxes)
        if shot.get("flow"):
            flows.setdefault(shot["flow"], []).append(out)
    for name, frames in flows.items():
        flow_gif(folder, name, frames)


if __name__ == "__main__":
    main()
