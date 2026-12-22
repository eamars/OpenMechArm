"""The two views of each frame side by side with a caption, as one animation.

    python sim/apps/film/compose.py <frames folder> <frames.json> <out stem>

Writes <stem>.webp (1280 wide), <stem>.gif (640 wide, for viewers that do not play WebP) and two stills. Needs Pillow, which comes with matplotlib.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

STILLS = (("layer", 600), ("slow", 1100))       # frames kept as pictures


def main() -> int:
    folder, told, stem = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), sys.argv[3]
    layers, frames, slow = told["layers"], told["frames"], told.get("slow", [61, 63])
    font, small = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arial.ttf", 16)

    def picture(k, width):
        f = frames[k]
        wide, near = (Image.open(folder / f"{v}-{k:04d}.png").convert("RGB") for v in ("wide", "near"))
        both = Image.new("RGB", (wide.width + near.width, wide.height))
        both.paste(wide, (0, 0))
        both.paste(near, (wide.width, 0))
        draw = ImageDraw.Draw(both)
        title = "The whole boat, speeded up" if f["part"] == "lapse" else f"Layers {slow[0]} to {slow[1]}, step by step"
        draw.text((18, 14), title, font=font, fill=(235, 235, 235))
        draw.text((18, 44), f"layer {f['layer']} of {layers}   nozzle leaning {f['lean']:.0f}°" + ("" if f["laid"] else "   (hop)"), font=small, fill=(200, 200, 205))
        draw.rectangle([18, both.height - 22, 18 + int((both.width - 36) * f["layer"] / layers), both.height - 16], fill=(230, 180, 40))
        if width != both.width:
            both = both.resize((width, round(both.height * width / both.width)), Image.LANCZOS)
        return both

    for kind, width, every, ms, more in (("webp", 1280, 2, 66, dict(quality=62, method=4)), ("gif", 640, 4, 133, dict(optimize=False))):
        shots = [picture(k, width) for k in range(0, len(frames), every)]
        if kind == "gif":
            first = shots[0].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
            shots = [first] + [s.quantize(colors=64, palette=first) for s in shots[1:]]
        out = f"{stem}.{kind}"
        shots[0].save(out, save_all=True, append_images=shots[1:], duration=ms, loop=0, **more)
        print(out, len(shots), "frames", round(Path(out).stat().st_size / 1e6, 1), "MB")
    for name, k in STILLS:
        if k < len(frames):
            picture(k, 1600).save(f"{stem}-{name}.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
