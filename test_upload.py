import unittest

from upload import before_after, fill_template

SHOTS = [{"name": "1-button", "sides": ["main", "branch"]}, {"name": "2-new", "sides": ["branch"], "mark": False}]
BOXES = {"1-button-main": [{"label": "1"}], "1-button-branch": [{"label": "1"}, {"label": "2", "note": "เพิ่มหมายเหตุ"}]}
LINKS = {"1-button": "![1-button](/uploads/a/1-button.png)", "2-new": "![2-new](/uploads/b/2-new.png)"}


class BeforeAfter(unittest.TestCase):
    def test_every_shot_gets_its_link_and_a_line_per_box(self):
        text = before_after(SHOTS, BOXES, LINKS)
        self.assertIn("### 1. 1-button\n\n![1-button](/uploads/a/1-button.png)", text)
        self.assertIn("1. ก่อน: ... หลัง: ...\n2. เพิ่มหมายเหตุ", text)
        self.assertIn("### 2. 2-new\n\n![2-new](/uploads/b/2-new.png)\n\nไม่มีจุดที่มีหมายเลข", text)

    def test_only_the_before_after_section_is_replaced(self):
        template = "## What changed\n\nx\n\n## Before / after\n\nold\n\n## How it was checked\n\ny\n"
        filled = fill_template(template, "## Before / after\n\nnew\n")
        self.assertEqual(filled, "## What changed\n\nx\n\n## Before / after\n\nnew\n\n## How it was checked\n\ny\n")


if __name__ == "__main__":
    unittest.main()
