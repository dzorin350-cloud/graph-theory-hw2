"""Interactive pet segmentation on the bundled photos."""

import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from graph_cut import segment


SCALE = 4


"""Map a preview click to a pixel in the working image."""
def clicked_pixel(x, y, size):
    point = (x // SCALE, y // SCALE)
    if 0 <= point[0] < size[0] and 0 <= point[1] < size[1]:
        return point
    return None


"""Display the photo, collect labelled seeds and render the computed mask."""
class PetWindow:
    """Build the controls and open the first photo."""
    def __init__(self, root, dataset, resize):
        self.resize = resize
        self.photos = {p.stem: p for p in sorted((dataset / "images/images").glob("*.jpg"))
                       if not p.name.startswith("._")}
        if not self.photos:
            raise ValueError(f"No photos found in {dataset / 'images/images'}")

        root.title("Pet segmentation")
        frame = ttk.Frame(root, padding=12)
        frame.pack()
        self.choice = ttk.Combobox(frame, values=list(self.photos), state="readonly")
        self.choice.grid(row=0, column=0, sticky="w")
        self.choice.current(0)
        self.choice.bind("<<ComboboxSelected>>", self.open_photo)

        controls = ttk.Frame(frame)
        controls.grid(row=0, column=1)
        self.mode = tk.StringVar(value="Pet")
        for label in ("Pet", "Background"):
            ttk.Radiobutton(controls, text=label, variable=self.mode, value=label).pack(side="left")
        self.run_button = ttk.Button(controls, text="Run cut", command=self.run_cut)
        self.run_button.pack(side="left")

        self.canvas = tk.Canvas(frame, highlightthickness=0, borderwidth=0)
        self.canvas.grid(row=2, column=0, sticky="nw")
        self.canvas.bind("<Button-1>", self.mark)
        self.result = ttk.Label(frame, anchor="center")
        self.result.grid(row=2, column=1)
        for column, title in enumerate(("Photo and seeds", "Pet mask")):
            ttk.Label(frame, text=title).grid(row=1, column=column, pady=6)
        self.status = ttk.Label(frame)
        self.status.grid(row=3, columnspan=2, sticky="w")
        self.open_photo()

    """Fit the selected photo to the graph grid and reset its annotations."""
    def open_photo(self, event=None):
        with Image.open(self.photos[self.choice.get()]) as original:
            self.image = self.resize(original)
        self.labels = {}
        self.preview_size = tuple(v * SCALE for v in self.image.size)
        self.preview = ImageTk.PhotoImage(self.image.resize(self.preview_size, Image.Resampling.NEAREST))
        self.canvas.configure(width=self.preview_size[0], height=self.preview_size[1])
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.preview, anchor="nw")
        self.result.configure(image="", text="Add seeds to preview the mask")
        self.status.configure(text="Mark at least one pet pixel and one background pixel.")
        self.run_button.state(["disabled"])

    """Assign the selected class to the clicked pixel, replacing any earlier label."""
    def mark(self, event):
        point = clicked_pixel(event.x, event.y, self.image.size)
        if point is None:
            return

        label = self.mode.get()
        self.labels[point] = label
        x, y = (v * SCALE for v in point)
        tag = f"seed-{x}-{y}"
        self.canvas.delete(tag)
        self.canvas.create_rectangle(x, y, x + SCALE, y + SCALE, outline="white",
                                     fill="teal" if label == "Pet" else "orange", tags=tag)

        self.result.configure(image="", text="Run cut to update the mask")
        pet_count = list(self.labels.values()).count("Pet")
        bg_count = len(self.labels) - pet_count
        self.status.configure(text=f"Pet seeds: {pet_count}    Background seeds: {bg_count}")
        self.run_button.state(["!disabled"] if pet_count and bg_count else ["disabled"])

    """Run the same graph cut as the CLI using the current clicks."""
    def run_cut(self):
        pet = [p for p, label in self.labels.items() if label == "Pet"]
        background = [p for p, label in self.labels.items() if label == "Background"]
        mask, value = segment(self.image, pet, background)
        self.mask_preview = ImageTk.PhotoImage(mask.resize(self.preview_size, Image.Resampling.NEAREST))
        self.result.configure(image=self.mask_preview, text="")
        self.status.configure(text=f"Cut capacity: {value}. Add a seed to refine the mask.")


"""Start the Tkinter event loop."""
def launch(dataset, resize):
    root = tk.Tk()
    PetWindow(root, dataset, resize)
    root.mainloop()
