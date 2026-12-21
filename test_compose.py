import unittest

from PIL import Image

from compose import draw_marks, without_overlap


def box(y, height):
    return {"x": 0, "y": y, "width": 10, "height": height, "label": "1"}


class WithoutOverlap(unittest.TestCase):
    def test_a_box_ends_above_the_next_one_inside_it(self):
        self.assertEqual([b["height"] for b in without_overlap([box(100, 300), box(250, 50)])], [134, 50])

    def test_separate_boxes_and_the_input_stay_as_they_are(self):
        boxes = [box(100, 50), box(200, 50)]
        self.assertEqual(without_overlap(boxes), boxes)
        overlapping = [box(100, 300), box(250, 50)]
        without_overlap(overlapping)
        self.assertEqual(overlapping[0]["height"], 300)


class DrawMarks(unittest.TestCase):
    def test_a_box_is_red_around_the_target_and_leaves_the_inside_alone(self):
        image = draw_marks(Image.new("RGB", (200, 200), "white"), [{"x": 40, "y": 40, "width": 30, "height": 20, "label": "1"}], scale=2)
        self.assertEqual(image.getpixel((150, 120))[:3], (255, 59, 48))  # right edge of the box: (40+30)*2 + 6*2 = 152
        self.assertEqual(image.getpixel((110, 100)), (255, 255, 255))  # inside the target

    def test_a_dashed_box_has_gaps(self):
        image = draw_marks(Image.new("RGB", (400, 200), "white"), [{"x": 40, "y": 40, "width": 120, "height": 20, "label": "2", "dashed": True}], scale=2)
        top = [image.getpixel((x, 64))[:3] == (255, 59, 48) for x in range(110, 300)]
        self.assertTrue(any(top) and not all(top))


if __name__ == "__main__":
    unittest.main()
