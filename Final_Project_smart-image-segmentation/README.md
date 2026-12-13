# Interactive pet segmentation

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
