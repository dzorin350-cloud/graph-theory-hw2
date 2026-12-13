# Interactive pet segmentation

## Identity

| Field | Details |
|---|---|
| Project title | Interactive pet segmentation with max-flow/min-cut |
| Group name / number | |
| Members, full names and student IDs (NRP) | |
| Course | Graph Theory |
| Class / section | |

## Problem statement

A volunteer preparing adoption photos needs a foreground mask of the animal. A few pet and background clicks supply colour examples. A colour-only rule can mistake furniture for fur. The graph also considers adjacent pixels when deciding where the foreground ends.

## Data explanation

The Oxford-IIIT Pet photos and annotations were downloaded locally from the [Oxford dataset page](https://www.robots.ox.ac.uk/~vgg/data/pets/). This repository includes 12 JPEG photos and their matching PNG trimaps, paired by filename. Two Abyssinian images were used for development. The evaluation set contains five other cats and five dogs. Original usage terms and attribution are in [the dataset README](data/annotations/annotations/README).

The program converts each photo to RGB and limits the longest side to 96 pixels while preserving its proportions. For scoring, nearest-neighbour resizing preserves the trimap labels: 1 for pet, 2 for background and 3 for uncertain border. The trimap is used only for reference and evaluation.

## Graph implementation

Each pixel is a vertex identified by its (x, y) coordinates. NetworkX stores the directed network as adjacency dictionaries. For each pixel p, the capacity from the source to p is the distance to the nearest background seed colour. The capacity from p to the sink is the distance to the nearest pet seed colour. Distance is the integer mean absolute difference across RGB channels. A penalty of 352 fixes each seed label.

Horizontal and vertical neighbours have opposing arcs of capacity max(1, 24 - colour distance). Separating similar colours therefore costs more. NetworkX computes the minimum cut using its default preflow-push maximum-flow solver. Pixels in the source partition become white in the output mask.

For N pixels and K seeds, building the network takes O(NK) time and O(N) graph space. There are N + 2 vertices and O(N) arcs. The NetworkX preflow-push solver has a worst-case time bound of O(V² sqrt(E)) for V vertices and E arcs.

## Installation and live demo

From the project directory, install the dependencies and start the interface with Python 3.13 and Tkinter.

~~~powershell
py -m pip install -r requirements.txt
py src/run.py gui
~~~

Choose one of the 12 photos. Select **Pet** or **Background** and click the photo to mark a pixel. After marking both classes, select **Run cut**. White pixels in the mask belong to the pet. To correct a mistake, add a seed or relabel an existing seed and run the cut again. Changing photos clears the current annotations.

## Terminal commands

~~~powershell
py -m unittest discover -s src -v
py src/run.py toy
py src/run.py prepare
py src/run.py segment
py src/run.py segment --seeds data/seeds/ex_Abyssinian_111.json
~~~

Python sources live in `src`. The two JSON examples live in `data/seeds`. Coordinates are zero-based on the resized RGB photo (longest side at most 96 pixels). Both the GUI and CLI use the same resizing and graph-cut functions. The CLI writes binary masks to `output` and accepts an alternative directory with `--output`.

The bundled Oxford-IIIT Pet sample contains two development photos and ten evaluation photos. Preparation checks the 12 photo/trimap pairs and writes a CSV manifest and a preview. The graph cut uses only the RGB photo and the seeds. See the dataset attribution in `data/annotations/annotations/README`.


## Evaluation notebook

Open [the executed benchmark](notebooks/benchmark.ipynb) to see all scores and figures. To repeat the experiment, run the following command from the project directory and choose **Run All Cells**.

~~~powershell
py -m jupyterlab notebooks/benchmark.ipynb
~~~

Each evaluation photo has three pet seeds and three background seeds saved in `data/seeds/evaluation`. Both methods use these same clicks. The notebook calls the Python implementation in `src/evaluation.py`. IoU counts pet overlap on pixels labelled 1 or 2. Each photo contributes equally to the mean.

Mean foreground IoU was 0.722 for nearest-seed colour and 0.737 for graph cut. Eight of ten scores increased. The largest gain was on Ragdoll_33 (+0.048). The hardest image for both methods was english_cocker_spaniel_90 (0.229 and 0.274). These results describe ten images with one fixed set of clicks per image.

## Sample cases

## AI disclosure

See [AI_DISCLOSURE.md](AI_DISCLOSURE.md).
