import unittest

from PIL import Image

from graph_cut import four_pixel_example, segment
from run import resized


class GraphCutTests(unittest.TestCase):
    """Check the partition and cost from the four-pixel example."""
    def test_slide_example(self):
        self.assertEqual(four_pixel_example(), (2, {"A", "C"}))

    """Check the mask and cut cost along a two-row boundary."""
    def test_two_colour_regions(self):
        image = Image.new("RGB", (4, 2), "white")
        image.paste("black", (0, 0, 2, 2))

        mask, value = segment(image, [(0, 0)], [(3, 0)])

        self.assertEqual(mask.tobytes(), bytes([255, 255, 0, 0] * 2))
        self.assertEqual(value, 2)

    """Check seed labels when both classes have the same colour."""
    def test_seeds_stay_fixed_even_for_identical_colours(self):
        mask, _ = segment(Image.new("RGB", (3, 3)), [(1, 1)], [(0, 0)])
        self.assertEqual(mask.getpixel((1, 1)), 255)
        self.assertEqual(mask.getpixel((0, 0)), 0)

    """Cover missing, out-of-bounds and overlapping seeds."""
    def test_reject_invalid_seeds(self):
        for pet in [[], [(2, 2)], [(0, 0)]]:
            with self.subTest(pet=pet), self.assertRaises(ValueError):
                segment(Image.new("RGB", (2, 2)), pet, [(0, 0)])

    """Check the output dimensions for a portrait photo."""
    def test_resize_preserves_portrait_shape(self):
        self.assertEqual(resized(Image.new("RGB", (375, 500))).size, (72, 96))


if __name__ == "__main__":
    unittest.main()
