"""Put an app capture inside Apple's iPhone 17 bezel and save it as the WebP the home page's app rows use.

    python3 tools/frame_iphone.py <capture> <out.webp> [--crop left,top,right,bottom] [--erase left,top,right,bottom]

--crop takes the screen out of a bigger image first, for apps whose only pictures are App Store
marketing images with a phone already drawn in them (TankLog). Without it the whole capture is used.
--erase paints over a box (in the capture's own pixels) with the color just left of it. TankLog's marketing
images draw their own Dynamic Island, which would show as a second one under the bezel's.
The output is 460 x 950, the size hub.py's DEVICE_PX gives the "reg" iPhone.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
BEZEL = ROOT / "assets/devices/iphone-17-black.webp"
OUT_SIZE = (460, 950)
# The screen opening in the 500 x 1033 bezel image, matching .ph.real .scr in the page CSS.
SCREEN = (19, 15, 462, 1003)
RADIUS = 72


def frame(capture, out, crop=None, erase=None):
    bezel = Image.open(BEZEL).convert("RGBA")
    shot = Image.open(capture).convert("RGBA")
    if erase:
        fill = shot.getpixel((erase[0] - 3, (erase[1] + erase[3]) // 2))
        ImageDraw.Draw(shot).rectangle(erase, fill=fill)
    if crop:
        shot = shot.crop(crop)
    x, y, w, h = SCREEN
    # Cover the opening: scale to fill it and trim whatever spills over, centered.
    k = max(w / shot.width, h / shot.height)
    shot = shot.resize((round(shot.width * k), round(shot.height * k)), Image.LANCZOS)
    left, top = (shot.width - w) // 2, (shot.height - h) // 2
    shot = shot.crop((left, top, left + w, top + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), RADIUS, fill=255)
    canvas = Image.new("RGBA", bezel.size, (0, 0, 0, 0))
    canvas.paste(shot, (x, y), mask)
    canvas.alpha_composite(bezel)
    canvas.resize(OUT_SIZE, Image.LANCZOS).save(out, "WEBP", quality=88, method=6)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("capture")
    p.add_argument("out")
    p.add_argument("--crop", help="left,top,right,bottom")
    p.add_argument("--erase", help="left,top,right,bottom")
    a = p.parse_args()
    box = lambda v: tuple(int(n) for n in v.split(",")) if v else None
    frame(a.capture, a.out, box(a.crop), box(a.erase))
