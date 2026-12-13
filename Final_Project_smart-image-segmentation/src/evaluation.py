"""Compare two segmentation methods on the fixed Oxford-IIIT Pet evaluation set."""

import json
from pathlib import Path

from PIL import Image

from graph_cut import distance, segment
from run import resized, read_reference


"""Classify each pixel by nearest seed colour. Colour ties go to the background."""
def colour_mask(image, pet, background):
    pet_colours = [image.getpixel(tuple(p)) for p in pet]
    bg_colours = [image.getpixel(tuple(p)) for p in background]
    mask = Image.new("L", image.size)

    for y in range(image.height):
        for x in range(image.width):
            colour = image.getpixel((x, y))
            if min(distance(colour, c) for c in pet_colours) < min(distance(colour, c) for c in bg_colours):
                mask.putpixel((x, y), 255)

    for point in pet:
        mask.putpixel(tuple(point), 255)
    for point in background:
        mask.putpixel(tuple(point), 0)
    return mask


"""Score foreground overlap, skipping uncertain trimap pixels."""
def pet_iou(mask, reference):
    if mask.size != reference.size:
        raise ValueError("Mask and reference dimensions must match.")
    intersection = union = 0
    for prediction, label in zip(mask.get_flattened_data(), reference.get_flattened_data()):
        if label == 3:
            continue
        intersection += prediction == 255 and label == 1
        union += prediction == 255 or label == 1
    return intersection / union if union else 1.0


"""Evaluate identical saved clicks and retain the images for visual inspection."""
def benchmark(data):
    rows, views = [], {}
    for path in sorted((data / "seeds/evaluation").glob("*.json")):
        seeds = json.loads(path.read_text())
        name = seeds["image_id"]
        with Image.open(data / "images/images" / (name + ".jpg")) as original:
            size = original.size
            image = resized(original)
        if list(image.size) != seeds["size"]:
            raise ValueError(f"Seed grid mismatch for {name}")

        pet, background = seeds["pet"], seeds["background"]
        cut, _ = segment(image, pet, background)
        colour = colour_mask(image, pet, background)
        reference = read_reference(data / "annotations/annotations/trimaps" / (name + ".png"), size, image.size)
        a, b = pet_iou(colour, reference), pet_iou(cut, reference)
        rows.append({"Photo": name, "Colour": a, "Graph cut": b, "Difference": b - a})
        views[name] = (image, colour, cut, reference)
    if len(rows) != 10:
        raise ValueError("Expected ten evaluation seed files.")
    return rows, views
