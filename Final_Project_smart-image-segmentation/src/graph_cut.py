"""Seeded RGB segmentation on a four-neighbour grid."""

from itertools import pairwise

import networkx as nx
from PIL import Image


"""Average the absolute RGB channel differences, rounding down."""
def distance(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) // 3


"""Return the cut cost and the pixels on the pet side."""
def minimum_cut(graph):
    value, (pet_side, _) = nx.minimum_cut(graph, "source", "sink")
    return value, pet_side - {"source"}


"""Solve the four-pixel network from the slides."""
def four_pixel_example():
    graph = nx.DiGraph()

    # Each horizontal path has a central bottleneck of one unit.
    for path in [("source", "A", "B", "sink"), ("source", "C", "D", "sink")]:
        for (u, v), capacity in zip(pairwise(path), (9, 1, 9)):
            graph.add_edge(u, v, capacity=capacity)

    # Add the return arcs and the vertical links between the two rows.
    for u, v, capacity in [("B", "A", 1), ("D", "C", 1), ("A", "C", 5),
                            ("C", "A", 5), ("B", "D", 5), ("D", "B", 5)]:
        graph.add_edge(u, v, capacity=capacity)

    return minimum_cut(graph)


"""Build a binary pet mask from labelled pixels and return its cut cost."""
def segment(image, pet_seeds, background_seeds):
    # Each seed must identify one pixel and belong to exactly one class.
    image = image.convert("RGB")
    pet, background = set(map(tuple, pet_seeds)), set(map(tuple, background_seeds))
    if not pet or not background or pet & background:
        raise ValueError("Use nonempty, disjoint pet and background seeds.")

    width, height = image.size
    for x, y in pet | background:
        if not (isinstance(x, int) and isinstance(y, int) and 0 <= x < width and 0 <= y < height):
            raise ValueError(f"Invalid seed {(x, y)} for image size {image.size}.")

    # Sample the seed colours once; every pixel will be compared with these RGB triples.
    colors = image.load()
    pet_colors = [colors[p] for p in pet]
    background_colors = [colors[p] for p in background]

    graph = nx.DiGraph()

    # Relabelling one pixel can save at most 255 in colour cost and 4 * 24 on its edges.
    # A penalty one unit above that bound forces a clicked pixel to keep its label.
    hard_cost = 1 + 255 + 4 * 24

    for y in range(height):
        for x in range(width):
            p = (x, y)

            # Compare this pixel with every seed colour in each class. The closest
            # colour determines the cost of assigning that class to the pixel.
            pet_cost = min(distance(colors[p], c) for c in pet_colors)
            bg_cost = min(distance(colors[p], c) for c in background_colors)

            # A background label cuts source -> p; a pet label cuts p -> sink.
            # Add the seed penalty only to the arc cut by a conflicting label.
            graph.add_edge("source", p, capacity=bg_cost + hard_cost * (p in pet))
            graph.add_edge(p, "sink", capacity=pet_cost + hard_cost * (p in background))

            # Visit right and down once; paired arcs charge for either cut direction.
            for q in [(x + 1, y), (x, y + 1)]:
                if q[0] < width and q[1] < height:
                    weight = max(1, 24 - distance(colors[p], colors[q]))
                    graph.add_edge(p, q, capacity=weight)
                    graph.add_edge(q, p, capacity=weight)

    # Paint the source-side pixels white on an initially black mask.
    value, pixels = minimum_cut(graph)
    mask = Image.new("L", image.size)
    for p in pixels:
        mask.putpixel(p, 255)

    return mask, value
