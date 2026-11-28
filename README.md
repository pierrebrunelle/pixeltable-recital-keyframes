<!-- pixeltable-example-app: 20261128-recital-keyframes -->
# Split long recordings into representative frames as an iterator view in Python

Declare an iterator view over the video table with frame_iterator(video, keyframes_only=True). Inserting a video extracts its keyframes into the view and computes every frame column (brightness, boxes, thumbnails) in the same operation; deleting the video removes them. Scene cuts are a computed column (Video.scene_detect_content), and sample(n_per_stratum=2, stratify_by=take_id) gives a few representative frames per recording. No ffmpeg script, no folder of JPEGs to keep in sync.

**Replaces:** ffmpeg scene-detect scripts + a folder of JPEGs

**Use case:** [pixeltable.com/learn/how-to/extract-keyframes-from-video](https://pixeltable.com/learn/how-to/extract-keyframes-from-video)

![organ-recital takes CLI built with Pixeltable](.github/social-preview.png)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-recital-keyframes?quickstart=1)
[![Built with Pixeltable](https://img.shields.io/badge/built%20with-Pixeltable-5b4bff)](https://pixeltable.com)
[![PyPI - pixeltable](https://img.shields.io/pypi/v/pixeltable?label=pixeltable)](https://pypi.org/project/pixeltable/)
[![GitHub stars](https://img.shields.io/github/stars/pixeltable/pixeltable?style=social)](https://github.com/pixeltable/pixeltable)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

An organist records several takes of each piece. takes holds one row per video; on insert Pixeltable computes its duration and content-based scene cuts (Video.scene_detect_content). keyframes is an iterator view built with frame_iterator(keyframes_only=True): only the encoder keyframes, each with brightness, the bounding box of the lit area drawn onto the frame (pixeltable.functions.vision.bboxes_draw), a thumbnail, and the angle of the brightness centroid computed with the trig functions in pixeltable.functions.math (atan, degrees, sign, sin, radians). frames samples one frame per second, and frame_sample is a view over a deterministic 50% sample(fraction=0.5, seed=7) of it, so the sample follows the takes as they are added or deleted. A small argparse CLI ingests takes, lists keyframes and scene cuts, draws a stratified sample per take (sample(n_per_stratum=..., stratify_by=take_id)) and exports the boxed keyframes as PNGs. No LLM or API key is needed.

[Pixeltable](https://pixeltable.com) is open-source, Python-native **multimodal AI data infrastructure**: tables, incremental computed columns, UDFs, indexes and serving in one library, running locally or on Pixeltable Cloud.

> ⭐ **Like this example?** Star [pixeltable/pixeltable](https://github.com/pixeltable/pixeltable) on GitHub. It helps other developers find it.

## What this example shows

- **Incremental computed columns** powered by plain Python UDFs (`@pxt.udf`)
- **Multimodal media columns** with configurable media destinations
- **Importable UDF module**: UDFs live in `udfs.py`; tables and queries live in `app.py` (Pixeltable resolves UDFs by module path)
- **`pixeltable.toml`** declares a local database and a **Pixeltable Cloud** database, so the same code deploys with `pxt db update`



## What's inside

| File | What it is |
|------|------------|
| `.devcontainer/devcontainer.json` | GitHub Codespaces / Dev Container config: Python 3.12, installs `requirements.txt` |
| `.github/social-preview.png` | Social preview image (1280x640) |
| `CITATION.cff` | Citation metadata (authors, license, release date, keywords) |
| `app.py` | Tables declared as Python classes and `@pxt.query` functions |
| `cli.py` | Recital keyframe CLI: ingest takes, list keyframes and scene cuts, sample frames, export a contact sheet |
| `data/take-bach-toccata.mp4` | Sample data |
| `data/take-messiaen-nativite.mp4` | Sample data |
| `data/take-widor-toccata.mp4` | Sample data |
| `make_data.py` | Write three short synthetic organ-recital takes into data/ (offline; needs ffmpeg on PATH) |
| `pixeltable.toml` | Project config: the local database plus a Pixeltable Cloud database (sizing, deploy excludes) |
| `udfs.py` | Pixeltable UDFs (`@pxt.udf`) in their own importable module, imported by `app.py` |
| `requirements.txt` / `pyproject.toml` | Dependencies (`pixeltable>=0.7.26`) |

**Tables**

| Table | Stored columns | Computed columns |
|-------|---------|------------------|
| `takes` | `take_id`, `piece`, `organist`, `video` | `duration_s`, `scenes`, `n_scenes` |
| `keyframes` | - | `luma`, `lit_box`, `thumb`, `boxed`, `offset`, `dx`, `dy`, `tilt_deg`, `side`, `swing` |
| `frames` | - | `luma` |
| `frame_sample` | - | - |

## Run in your browser (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-recital-keyframes?quickstart=1)

1. Click **Open in GitHub Codespaces** above (or [this link](https://codespaces.new/pierrebrunelle/pixeltable-recital-keyframes?quickstart=1)). The dev container installs Python 3.12 and `pixeltable>=0.7.26` from `requirements.txt`.
2. In the codespace terminal, create the tables, seed them and run the app:

   ```bash
   pxt schema update app.py recital
   python make_data.py                        # three short synthetic takes with hard cuts (offline, needs ffmpeg)
   python cli.py ingest data/*.mp4             # keyframes, per-second frames and scene cuts computed on insert
   python cli.py takes
   python cli.py keyframes take-widor-toccata
   python cli.py scenes
   python cli.py sample --per-take 2           # stratified sample per take
   python cli.py export output/                # boxed keyframes as PNGs
   python cli.py drop take-messiaen-nativite   # views follow the delete
   ```


## Quickstart

Requires Python 3.11+ and `pixeltable>=0.7.26`.

```bash
git clone https://github.com/pierrebrunelle/pixeltable-recital-keyframes.git
cd pixeltable-recital-keyframes
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Create the tables in a local catalog directory named `recital`
pxt schema update app.py recital

python make_data.py                        # three short synthetic takes with hard cuts (offline, needs ffmpeg)
python cli.py ingest data/*.mp4             # keyframes, per-second frames and scene cuts computed on insert
python cli.py takes
python cli.py keyframes take-widor-toccata
python cli.py scenes
python cli.py sample --per-take 2           # stratified sample per take
python cli.py export output/                # boxed keyframes as PNGs
python cli.py drop take-messiaen-nativite   # views follow the delete
```

## Deploy to Pixeltable Cloud

The same `app.py` runs on [Pixeltable Cloud](https://pixeltable.com). Sign in (or get a free trial database with `pxt new`), point the second database entry in `pixeltable.toml` at your own database, then deploy:

```bash
pxt login                       # or: export PIXELTABLE_API_KEY=<your-api-key>
# edit pixeltable.toml: name = 'pxt://<your-org>:<your-db>'
pxt db update pxt://<your-org>:<your-db>                 # build the image and upload the project
pxt schema update app.py pxt://<your-org>:<your-db>       # create the tables at the database root (no per-app folder)
```

Keep keys in environment variables or `pxt secret set`, never in code.

## Code walkthrough

**1. Business logic is plain Python, in `udfs.py`.** A `@pxt.udf` function can be used as a column expression. Pixeltable records UDFs by module path (`udfs.mean_luma`), so they live in their own importable module rather than inline in the app: the daemon, serving workers and Pixeltable Cloud import it again by that path.

```python
# udfs.py
@pxt.udf
def mean_luma(img: PIL.Image.Image) -> float:
    """Mean brightness (0-255) of a frame, from its grayscale histogram."""
    return float(PIL.ImageStat.Stat(img.convert('L')).mean[0])
```

**2. Tables are Python classes (`app.py`).** Annotated attributes are stored columns; attributes assigned an expression are **computed columns** (`luma`, `lit_box`, `thumb`, `boxed`, `offset`, `dx`, `dy`, `tilt_deg`, `side`, `swing`), evaluated incrementally on every insert or update and recomputed when their inputs change.

```python
# app.py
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
```

**3. Queries are functions (`app.py`).** `@pxt.query` wraps a Pixeltable query so it can be called from Python or exposed as a route:

```python
# app.py
@pxt.query
def keyframes_of(take_id: str):
    """Keyframes of one take in time order."""
    return (
        Keyframes.where(Keyframes.take_id == take_id)
        .order_by(Keyframes.pos)
        .select(Keyframes.pos, Keyframes.t_s, Keyframes.luma, Keyframes.tilt_deg)
    )
```

## FAQ

**What is the difference between keyframes_only and fps?**

keyframes_only=True returns only the frames the encoder stored as keyframes (I-frames), which are cheap to decode and usually sit at cuts; fps=1.0 returns one frame per second regardless of encoding. This app keeps both as separate views.

**How do I run object detection on the keyframes?**

Add a computed column on the keyframes view that calls a detector, for example huggingface.detr_for_object_detection(frame, model_id='facebook/detr-resnet-50') after pip install torch transformers. It runs once per keyframe on insert, and bboxes_draw can draw its boxes.

**Why does scene detection need extra packages?**

Video.scene_detect_content uses PySceneDetect. Without it every scene cell fails with 'This feature requires the scenedetect package'; install scenedetect and opencv-python-headless, then pxt recompute recital/takes scenes --errors-only -f.

**Does the sampled view stay current?**

Yes. frame_sample is defined by Frames.sample(fraction=0.5, seed=7); inserting or deleting a take updates it. A view accepts only unstratified fractional sampling; per-take samples are a query (sample(n_per_stratum=..., stratify_by=...)).

## Learn more

- 🌐 Website: https://pixeltable.com
- 📚 Docs: https://docs.pixeltable.com
- 💻 Source: https://github.com/pixeltable/pixeltable (⭐ star it if Pixeltable is useful to you)
- 📦 PyPI: https://pypi.org/project/pixeltable/
- 🎯 Use case: https://pixeltable.com/learn/how-to/extract-keyframes-from-video
- 🧩 More example apps: https://pierrebrunelle.github.io/awesome-pixeltable-apps/

**[More Pixeltable example apps →](https://pierrebrunelle.github.io/awesome-pixeltable-apps/)**

---

<sub>Built as part of a daily series of Pixeltable example apps · Pixeltable 0.7.26 · Python, incremental computed columns · Licensed under Apache-2.0.</sub>
