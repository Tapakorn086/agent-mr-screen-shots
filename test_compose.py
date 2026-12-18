import unittest

from compose import without_overlap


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


if __name__ == "__main__":
    unittest.main()
