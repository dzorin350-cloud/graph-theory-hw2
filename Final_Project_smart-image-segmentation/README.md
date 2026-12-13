# Seeded pet segmentation

Iteration 1 runs entirely from the terminal. From this directory, using Python 3.13:

```powershell
py -m pip install -r requirements.txt
py -m unittest -v
py run.py prepare
py run.py toy
py run.py segment
```

The tests use tiny in-memory images. Only the preparation and real-image commands need the local Oxford-IIIT Pet dataset. Use `--dataset PATH` if it is outside the default sibling directory `Dataset`.

* **prepare** pairs files by image ID, checks image dimensions and trimap labels, and writes the selection to `output/sample.csv`. The development image is Abyssinian_10. Six cats and six dogs from the official test list are reserved when available (fixed random seed 42). In `output/pair.png`, the photo is on the left and the reference is on the right: green for pet, grey for background and yellow for uncertain border.
* **toy** runs the four-pixel example. Expected cut capacity: 2. Expected pet vertices: A and C.
* **segment** reads the photo and the seed file and writes a single-channel PNG with white pet pixels and black background pixels. The reference trimap is used only during preparation. A high cut capacity is not a quality score.

To change the input, copy `example.json` and pass the copy with `--seeds my_seeds.json`. Coordinates are zero-based `[x, y]` on the resized photo, measured from the top left. The longest side is capped at 96 pixels and the aspect ratio is preserved. Supply at least one distinct seed per class. Use `--output PATH` to keep runs in separate directories.

The solver in `graph_cut.py` labels pixels using RGB distance to the closest seed of each class and a cost for separating adjacent pixels of similar colour. NetworkX computes the minimum cut. The source side is the pet.
