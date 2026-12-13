"""Prepare the sample and run the graph cut without a display."""

import argparse
import csv
import json
import random
from pathlib import Path

from PIL import Image

from graph_cut import four_pixel_example, segment


HERE = Path(__file__).resolve().parent
SEEDS_DIR = HERE.parent / "data" / "seeds"


"""Scale the RGB image to fit 96 x 96 while preserving its proportions."""
def resized(image):
    image = image.convert("RGB")
    image.thumbnail((96, 96), Image.Resampling.BOX)
    return image


"""Validate the trimap and resize it while preserving its labels."""
def read_reference(path, original_size, target_size):
    with Image.open(path) as ref:
        if ref.size != original_size or not set(ref.get_flattened_data()) <= {1, 2, 3}:
            raise ValueError(f"Unexpected trimap size or labels: {path}")
        return ref.resize(target_size, Image.Resampling.NEAREST)


"""Save the verified sample list and a preview of the development pair."""
def prepare(dataset, photo, trimap, output):
    # Group available test pairs by species, keeping the development photo separate.
    test_file = trimap.parent.parent / "test.txt"
    image_dir, mask_dir = photo.parent, trimap.parent
    pools = {"1": [], "2": []}
    for line in test_file.read_text().splitlines():
        name, _, species, _ = line.split()
        if name != photo.stem and (image_dir / f"{name}.jpg").is_file() and (mask_dir / f"{name}.png").is_file():
            pools[species].append(name)

    # A fixed random seed makes the evaluation sample reproducible.
    rng = random.Random(42)
    rows = [("development", "cat", photo.stem)]
    for species, names in pools.items():
        rng.shuffle(names)
        for name in names[:6]:
            rows.append(("evaluation", "cat" if species == "1" else "dog", name))

    # Check each selected trimap against its original photo before recording the pair.
    records = []
    for split, species, name in rows:
        jpg, png = image_dir / f"{name}.jpg", mask_dir / f"{name}.png"
        with Image.open(jpg) as photo_file:
            small = resized(photo_file)
            reference = read_reference(png, photo_file.size, small.size)

        if split == "development":
            # Colour the preview by label: pet green, background grey, uncertain border yellow.
            palette = [0, 0, 0, 8, 119, 106, 220, 225, 220, 234, 184, 91]
            display = Image.frombytes("P", reference.size, reference.tobytes())
            display.putpalette(palette)

            preview = Image.new("RGB", (small.width * 2, small.height))
            preview.paste(small)
            preview.paste(display.convert("RGB"), (small.width, 0))
            preview.resize((preview.width * 3, preview.height * 3), Image.Resampling.NEAREST).save(output / "pair.png")

        records.append((split, species, name, jpg.relative_to(dataset), png.relative_to(dataset)))

    with (output / "sample.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("split", "species", "image_id", "photo", "trimap"))
        writer.writerows(records)

    print(f"Verified {len(records)} pairs. See sample.csv and pair.png in {output}")


"""Run the selected command: toy, prepare, or segment."""
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "toy", "segment"])
    parser.add_argument("--dataset", type=Path, default=HERE.parent / "data")
    parser.add_argument("--seeds", type=Path, default=SEEDS_DIR / "example.json")
    parser.add_argument("--output", type=Path, default=HERE.parent / "output")
    args = parser.parse_args()

    if args.action == "toy":
        value, pet = four_pixel_example()
        print(f"Cut capacity: {value}. Pet pixels: {sorted(pet)}")
        return

    try:
        seeds = json.loads(args.seeds.read_text())
        name = seeds["image_id"]
        photo = next(args.dataset.rglob(f"{name}.jpg"), None)
        if photo is None:
            raise ValueError(f"Photo missing: {name}.jpg")
        args.output.mkdir(parents=True, exist_ok=True)

        if args.action == "prepare":
            if name != "Abyssinian_10":
                raise ValueError("Sample preparation uses the default development photo.")
            trimap = next(args.dataset.rglob(f"{name}.png"), None)
            if trimap is None:
                raise ValueError(f"Trimap missing: {name}.png")
            prepare(args.dataset, photo, trimap, args.output)
            return

        # Seed coordinates were recorded on the resized photo; verify that grid before use.
        with Image.open(photo) as original:
            image = resized(original)
        if list(image.size) != seeds["size"]:
            raise ValueError("Seed coordinates must refer to the resized image.")

        mask, value = segment(image, seeds["pet"], seeds["background"])
        dest = args.output / f"{name}_mask.png"
        mask.save(dest)
        print(f"Mask: {dest} | {image.size} | cut capacity: {value}")
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
