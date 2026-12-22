import unittest

from PIL import Image

from compose import flow_gif, with_notes, notes_of, diff_regions, draw_marks, inside_any, merged, without_overlap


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


def page(*rects):
    image = Image.new("RGB", (400, 300), "white")
    for rect in rects:
        image.paste("black", rect)
    return image


class DiffRegions(unittest.TestCase):
    def test_each_separate_change_is_one_region_in_css_px(self):
        regions = diff_regions(page(), page((20, 20, 60, 40), (200, 200, 260, 240)), scale=2)
        self.assertEqual(regions, [{"x": 10, "y": 10, "width": 20, "height": 10}, {"x": 100, "y": 100, "width": 30, "height": 20}])

    def test_equal_pages_and_tiny_specks_give_nothing(self):
        self.assertEqual(diff_regions(page(), page((50, 50, 53, 53)), scale=2), [])

    def test_a_region_inside_a_box_counts_as_marked(self):
        region = {"x": 10, "y": 10, "width": 20, "height": 10}
        self.assertTrue(inside_any(region, [{"x": 8, "y": 8, "width": 30, "height": 20}]))
        self.assertFalse(inside_any(region, [{"x": 100, "y": 100, "width": 30, "height": 20}]))


class Notes(unittest.TestCase):
    def test_notes_come_once_per_label_in_order(self):
        shot = {"name": "a", "sides": ["main", "branch"]}
        boxes = {"a-main": [{"label": "2", "note": "สอง"}], "a-branch": [{"label": "1", "note": "หนึ่ง"}, {"label": "2", "note": "สอง"}, {"label": "3"}]}
        self.assertEqual(notes_of(shot, boxes), [("1", "หนึ่ง"), ("2", "สอง")])

    def test_a_long_note_wraps_and_makes_the_image_taller(self):
        canvas = Image.new("RGB", (600, 100), "white")
        one = with_notes(canvas, [("1", "สั้น")])
        long = with_notes(canvas, [("1", "ยาวมาก" * 40)])
        self.assertGreater(one.height, 100)
        self.assertGreater(long.height, one.height)
        self.assertIs(with_notes(canvas, []), canvas)


class Merged(unittest.TestCase):
    def test_close_hints_become_one_box(self):
        # pagination: a page-size select and arrow buttons a few px apart gave several stacked "?" boxes
        regions = [{"x": 1150, "y": 455, "width": 50, "height": 25}, {"x": 1180, "y": 462, "width": 20, "height": 15},
                   {"x": 1880, "y": 455, "width": 30, "height": 25}, {"x": 1900, "y": 450, "width": 20, "height": 30}]
        self.assertEqual(merged(regions), [{"x": 1880, "y": 450, "width": 40, "height": 30},
                                           {"x": 1150, "y": 455, "width": 50, "height": 25}])

    def test_far_hints_stay_apart(self):
        regions = [{"x": 0, "y": 0, "width": 10, "height": 10}, {"x": 0, "y": 100, "width": 10, "height": 10}]
        self.assertEqual(len(merged(regions)), 2)


class FlowGif(unittest.TestCase):
    def test_frames_of_different_sizes_become_one_looping_gif(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out").mkdir()
            frames = []
            for i, size in enumerate([(100, 50), (120, 40)]):
                frames.append(folder / f"f{i}.png")
                Image.new("RGB", size, "red").save(frames[-1])
            with Image.open(flow_gif(folder, "flow", frames)) as gif:
                self.assertEqual((gif.size, gif.n_frames), ((120, 50), 2))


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
