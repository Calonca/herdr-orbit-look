#!/usr/bin/env python3
"""The blurred copy of a background picture of the person's own, for the glass
(glass.js): herdr-app has no backdrop blur. The orbit mod runs it (layout.js
blurBackground); the generated background ships with its own copy.

  blur.py <home> <picture>    prints {"blur", "width", "height"}: the copy,
                              relative to herdr-app's home, and the picture's size

The copy is small (the GPU smooths it when it is drawn large), in
data/orbit-blur/, named after the picture, its size and its time: made once,
again when the picture changes. Pillow makes it, or ImageMagick, or ffmpeg,
whichever is there.
"""
import glob, hashlib, json, os, shutil, subprocess, sys

WIDTH = 960
RADIUS = round(WIDTH * 0.012)
SIZE = ".json"


def with_pillow(src, out):
    from PIL import Image, ImageFilter
    image = Image.open(src)
    size = image.size
    small = image.convert("RGB").resize((WIDTH, max(1, round(WIDTH * size[1] / size[0]))))
    small.filter(ImageFilter.GaussianBlur(RADIUS)).save(out)
    return size


def with_magick(src, out):
    tool = shutil.which("magick") or shutil.which("convert")
    run = subprocess.run([tool, f"{src}[0]", "-format", "%w %h\n", "-write", "info:", "-background", "black", "-alpha", "remove",
                          "-resize", f"{WIDTH}x", "-blur", f"0x{RADIUS}", out], check=True, capture_output=True, text=True)
    return tuple(int(v) for v in run.stdout.split()[:2])


def with_ffmpeg(src, out):
    size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                           "-of", "csv=p=0", src], check=True, capture_output=True, text=True).stdout
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-noautorotate", "-i", src, "-frames:v", "1",
                    "-vf", f"scale={WIDTH}:-1,gblur=sigma={RADIUS}", out], check=True, capture_output=True)
    return tuple(int(v) for v in size.strip().split(",")[:2])


def blurred(home, picture, ways=(with_pillow, with_magick, with_ffmpeg)):
    src = os.path.join(home, picture)
    st = os.stat(src)
    key = hashlib.sha256(f"{picture}\0{st.st_size}\0{st.st_mtime_ns}".encode()).hexdigest()[:16]
    folder = os.path.join(home, "data", "orbit-blur")
    out = os.path.join(folder, key + ".png")
    if not os.path.exists(out + SIZE):
        os.makedirs(folder, exist_ok=True)
        size = None
        for way in ways:
            try:
                size = way(src, out)
                break
            except Exception as e:
                print(f"{way.__name__}: {e}", file=sys.stderr)
        if not size:
            raise SystemExit("no program here can blur it: install Pillow (python3-pillow), ImageMagick or ffmpeg")
        with open(out + SIZE, "w") as f:
            json.dump(size, f)
        for old in glob.glob(os.path.join(folder, "*")):
            if not os.path.basename(old).startswith(key):
                os.remove(old)
    width, height = json.load(open(out + SIZE))
    return {"blur": os.path.relpath(out, home), "width": width, "height": height}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(blurred(*sys.argv[1:])))
