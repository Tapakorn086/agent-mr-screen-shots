"""Upload images to a GitLab project and print the Markdown for an MR description. See README.md."""
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

HOST = os.environ.get("GITLAB_HOST")  # a self-managed GitLab, e.g. gitlab.example.com; not set = the default host of glab


def upload(project, image):
    hostname = ["--hostname", HOST] if HOST else []
    command = ["glab", "api", *hostname, "--method", "POST", f"projects/{quote(project, safe='')}/uploads", "--form", f"file=@{image}"]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"{image.name}: upload failed\n{result.stderr.strip()}")
    return json.loads(result.stdout)["markdown"]


def labels_of(shot, boxes):
    """The box numbers of a shot over all its sides, with the note of each if there is one."""
    notes = {}
    for side in shot["sides"]:
        for box in boxes.get(f"{shot['name']}-{side}", []):
            notes[box["label"]] = notes.get(box["label"]) or box.get("note")
    return sorted(notes.items(), key=lambda item: int(item[0]) if item[0].isdigit() else 0)


def before_after(shots, boxes, links):
    parts = ["## Before / after", "", "<!-- ซ้าย: main ขวา: branch นี้ ใช้ข้อมูลทดสอบเท่านั้น -->", ""]
    for number, shot in enumerate(shots, 1):
        parts += [f"### {number}. {shot['name']}", "", links[shot["name"]], ""]
        labels = labels_of(shot, boxes)
        parts += [f"{label}. {note}" if note else f"{label}. ก่อน: ... หลัง: ..." for label, note in labels]
        parts += [""] if labels else ["ไม่มีจุดที่มีหมายเลข", ""]
    return "\n".join(parts)


def fill_template(template, section):
    start = template.index("## Before / after")
    end = template.find("\n## ", start + 1)
    return template[:start] + section + (template[end:] if end != -1 else "\n")


def write_md(project, folder):
    shots = json.loads((folder / "shots.json").read_text())
    boxes = json.loads((folder / "boxes.json").read_text())
    images = {shot["name"]: folder / "out" / f"{shot['name']}.png" for shot in shots}
    missing = [str(image) for image in images.values() if not image.is_file()]
    if missing:
        sys.exit(f"no image yet, run make shots first: {', '.join(missing)}")
    links = {name: upload(project, image) for name, image in images.items()}
    template = (Path(__file__).resolve().parent / "mr-template.md").read_text()
    out = folder / "mr.md"
    out.write_text(fill_template(template, before_after(shots, boxes, links)))
    print(out)


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--md":
        return write_md(sys.argv[2], Path(sys.argv[3]))
    if len(sys.argv) < 3:
        sys.exit("usage: python3 upload.py <group/project> <image.png> [<image.png> ...]\n       python3 upload.py --md <group/project> <folder>")
    project, images = sys.argv[1], [Path(arg) for arg in sys.argv[2:]]
    unusable = [str(image) for image in images if image.suffix != ".png" or not image.is_file()]
    if unusable:
        sys.exit(f"not a PNG file: {', '.join(unusable)}")
    for image in images:
        print(upload(project, image), flush=True)


if __name__ == "__main__":
    main()
