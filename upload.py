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


def main():
    if len(sys.argv) < 3:
        sys.exit("usage: python3 upload.py <group/project> <image.png> [<image.png> ...]")
    project, images = sys.argv[1], [Path(arg) for arg in sys.argv[2:]]
    unusable = [str(image) for image in images if image.suffix != ".png" or not image.is_file()]
    if unusable:
        sys.exit(f"not a PNG file: {', '.join(unusable)}")
    for image in images:
        print(upload(project, image), flush=True)


if __name__ == "__main__":
    main()
