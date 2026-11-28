"""Write three short synthetic organ-recital takes into data/ (offline; needs ffmpeg on PATH).

Each take has hard cuts, so scene detection and keyframe extraction have something to find.
"""

import pathlib
import subprocess

DATA = pathlib.Path(__file__).parent / 'data'

TAKES = {
    'take-bach-toccata.mp4': [
        '-f', 'lavfi', '-i', 'testsrc2=size=320x240:rate=24:duration=3',
        '-f', 'lavfi', '-i', 'mandelbrot=size=320x240:rate=24',
        '-f', 'lavfi', '-i', 'smptebars=size=320x240:rate=24:duration=2',
        '-f', 'lavfi', '-i', 'sine=frequency=440:duration=8',
        '-filter_complex', '[1:v]trim=duration=3,setpts=PTS-STARTPTS[m];[0:v][m][2:v]concat=n=3:v=1:a=0[v]',
        '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-g', '24', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
    ],
    'take-widor-toccata.mp4': [
        '-f', 'lavfi', '-i', 'color=c=navy:size=320x240:rate=24:duration=2',
        '-f', 'lavfi', '-i', 'life=size=320x240:rate=24:mold=10:ratio=0.3',
        '-f', 'lavfi', '-i', 'color=c=orange:size=320x240:rate=24:duration=2',
        '-filter_complex', '[1:v]trim=duration=3,setpts=PTS-STARTPTS,format=yuv420p[l];[0:v][l][2:v]concat=n=3:v=1:a=0[v]',
        '-map', '[v]', '-c:v', 'libx264', '-g', '48', '-pix_fmt', 'yuv420p',
    ],
    'take-messiaen-nativite.mp4': [
        '-f', 'lavfi', '-i', 'gradients=size=320x240:rate=24:duration=6:speed=0.05',
        '-c:v', 'libx264', '-g', '72', '-pix_fmt', 'yuv420p',
    ],
}

if __name__ == '__main__':
    DATA.mkdir(exist_ok=True)
    for name, args in TAKES.items():
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *args, str(DATA / name)], check=True)
        print('wrote', DATA / name)
