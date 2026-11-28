"""Recital keyframe CLI: ingest takes, list keyframes and scene cuts, sample frames, export a contact sheet.

    pxt schema update app.py recital
    python cli.py ingest data/*.mp4
    python cli.py takes
    python cli.py keyframes take-bach-toccata
    python cli.py scenes
    python cli.py sample --per-take 2
    python cli.py export output/
    python cli.py drop take-messiaen-nativite
"""

from __future__ import annotations

import argparse
import pathlib
import sys

import pixeltable as pxt
import pixeltable.functions as pxtf

DIR = 'recital'


def t(name: str):
    return pxt.get_table(f'{DIR}/{name}')


def show(label: str, st) -> None:
    rc = st.row_count_stats
    print(f'{label}: inserted={rc.inserted_rows} deleted={rc.deleted_rows} updated={rc.updated_rows} '
          f'excs={rc.num_excs}')


def cmd_ingest(a) -> None:
    takes = t('takes')
    rows = []
    for p in a.files:
        stem = pathlib.Path(p).stem
        piece = stem.removeprefix('take-').replace('-', ' ')
        rows.append({'take_id': stem, 'piece': piece, 'organist': a.organist, 'video': p})
    show('takes.insert', takes.insert(rows, on_error='ignore'))


def cmd_takes(a) -> None:
    takes = t('takes')
    kf = t('keyframes')
    counts = kf.group_by(kf.take_id).select(kf.take_id, n=pxtf.count(kf.pos)).collect()
    n_by = {r['take_id']: r['n'] for r in counts}
    for r in takes.order_by(takes.take_id).select(takes.take_id, takes.duration_s, takes.n_scenes).collect():
        print(f"{r['take_id']:28s} {r['duration_s']:5.1f}s scenes={r['n_scenes']} keyframes={n_by.get(r['take_id'], 0)}")


def cmd_keyframes(a) -> None:
    kf = t('keyframes')
    q = kf.where(kf.take_id == a.take_id).order_by(kf.pos)
    for r in q.select(kf.pos, kf.t_s, kf.luma, kf.lit_box, kf.tilt_deg, kf.side, kf.swing).collect():
        print(f"#{r['pos']:<3d} t={r['t_s']:5.2f}s luma={r['luma']:6.1f} box={r['lit_box']} "
              f"tilt={r['tilt_deg']:6.1f}deg side={r['side']:+.0f} swing={r['swing']:+.2f}")


def cmd_scenes(a) -> None:
    takes = t('takes')
    for r in takes.order_by(takes.take_id).select(takes.take_id, takes.scenes).collect():
        cuts = ', '.join(f"{s['start_time']:.2f}s" for s in r['scenes'])
        print(f"{r['take_id']:28s} cuts at {cuts}")


def cmd_sample(a) -> None:
    fr = t('frames')
    q = fr.select(fr.take_id, fr.pos, fr.t_s, fr.luma).sample(n_per_stratum=a.per_take, stratify_by=fr.take_id, seed=a.seed)
    for r in sorted(q.collect(), key=lambda r: (r['take_id'], r['pos'])):
        print(f"{r['take_id']:28s} frame {r['pos']:2d} t={r['t_s']:4.1f}s luma={r['luma']:6.1f}")
    fs = t('frame_sample')
    print(f'frame_sample view: {fs.count()} of {fr.count()} per-second frames')


def cmd_export(a) -> None:
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    kf = t('keyframes')
    n = 0
    for r in kf.order_by(kf.take_id, kf.pos).select(kf.take_id, kf.pos, kf.boxed).collect():
        r['boxed'].save(out / f"{r['take_id']}-{r['pos']:03d}.png")
        n += 1
    print(f'wrote {n} keyframes to {out}/')


def cmd_drop(a) -> None:
    takes = t('takes')
    show('takes.delete', takes.delete(where=takes.take_id == a.take_id))


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog='cli.py')
    sub = p.add_subparsers(dest='cmd', required=True)
    i = sub.add_parser('ingest'); i.add_argument('files', nargs='+'); i.add_argument('--organist', default='guest organist')
    sub.add_parser('takes')
    k = sub.add_parser('keyframes'); k.add_argument('take_id')
    sub.add_parser('scenes')
    s = sub.add_parser('sample'); s.add_argument('--per-take', type=int, default=2); s.add_argument('--seed', type=int, default=0)
    e = sub.add_parser('export'); e.add_argument('out')
    d = sub.add_parser('drop'); d.add_argument('take_id')
    a = p.parse_args(argv)
    globals()[f'cmd_{a.cmd}'](a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
