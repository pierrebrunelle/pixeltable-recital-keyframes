# ruff: noqa: F821
"""Organ-recital keyframe extractor built with Pixeltable.

An organist records several takes of each piece. `Takes` holds one row per take video; Pixeltable
computes its duration and content-based scene cuts on insert. Two iterator views split every take
into frames and stay current as takes are added or deleted:

- `Keyframes`: only the encoder keyframes (`frame_iterator(keyframes_only=True)`), with brightness,
  the bounding box of the lit area drawn onto a thumbnail, and the angle of the brightness centroid
  (trig functions from `pixeltable.functions.math`).
- `Frames`: one frame per second, and `FrameSample`, a view over a deterministic 50% sample of it.

`cli.py` drives everything; there is no HTTP router.

    pxt schema update app.py recital
    python cli.py ingest data/*.mp4
    python cli.py keyframes
"""

from __future__ import annotations

import pixeltable as pxt
import pixeltable.functions as pxtf
from pixeltable.functions.video import frame_iterator

from udfs import luma_offset, mean_luma

TableModel = pxt.model_base()


class Takes(TableModel, name='takes'):
    """One recorded take of a piece."""

    take_id = pxt.Column(type=pxt.String, primary_key=True)
    piece: pxt.String
    organist: pxt.String
    video: pxt.Video
    duration_s = video.get_duration()
    scenes = video.scene_detect_content(fps=4.0, threshold=20.0, min_scene_len=4)
    n_scenes = scenes.len()


class Keyframes(
    TableModel,
    name='keyframes',
    base=Takes,
    iterator=frame_iterator(Takes.video, keyframes_only=True),
):
    """Encoder keyframes of every take: the cheap representative frames."""

    t_s = frame_attrs.time
    luma = mean_luma(frame)
    lit_box = frame.getbbox(alpha_only=False)
    thumb = frame.thumbnail([160, 120])
    boxed = pxtf.vision.bboxes_draw(frame, [lit_box], color='red')
    offset = luma_offset(frame)
    dx = offset.dx.astype(pxt.Float)
    dy = offset.dy.astype(pxt.Float)
    tilt_deg = (dy / (dx.abs() + 0.001)).atan().degrees()
    side = dx.sign()
    swing = (t_s.radians() * 90.0).sin()


class Frames(
    TableModel,
    name='frames',
    base=Takes,
    iterator=frame_iterator(Takes.video, fps=1.0),
):
    """One frame per second of every take."""

    t_s = frame_attrs.time
    luma = mean_luma(frame)


class FrameSample(TableModel, name='frame_sample', base=Frames.sample(fraction=0.5, seed=7)):
    """A deterministic 50% sample of the per-second frames, kept current as takes change."""

    bright = luma > 100.0


@pxt.query
def keyframes_of(take_id: str):
    """Keyframes of one take in time order."""
    return (
        Keyframes.where(Keyframes.take_id == take_id)
        .order_by(Keyframes.pos)
        .select(Keyframes.pos, Keyframes.t_s, Keyframes.luma, Keyframes.tilt_deg)
    )
