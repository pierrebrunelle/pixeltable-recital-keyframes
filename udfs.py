"""UDFs for the recital keyframe extractor. Pure Python, no table imports."""

from __future__ import annotations

import PIL.Image
import PIL.ImageStat

import pixeltable as pxt


@pxt.udf
def mean_luma(img: PIL.Image.Image) -> float:
    """Mean brightness (0-255) of a frame, from its grayscale histogram."""
    return float(PIL.ImageStat.Stat(img.convert('L')).mean[0])


@pxt.udf
def luma_offset(img: PIL.Image.Image) -> dict:
    """Offset of the brightness centroid from the frame center, each axis in [-1, 1].

    Returns {'dx': float, 'dy': float}; dy is positive towards the top of the frame.
    """
    g = img.convert('L').resize((32, 24))
    w, h = g.size
    px = list(g.getdata())
    total = float(sum(px)) or 1.0
    cx = sum((i % w) * v for i, v in enumerate(px)) / total
    cy = sum((i // w) * v for i, v in enumerate(px)) / total
    return {'dx': (cx - (w - 1) / 2) / ((w - 1) / 2), 'dy': ((h - 1) / 2 - cy) / ((h - 1) / 2)}
