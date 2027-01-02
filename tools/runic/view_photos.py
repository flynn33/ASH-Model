"""Render the registered Grumpan crops from two original JPEGs with Pillow 13.0.0."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

from .arg01 import DATA
from .compare_inscriptions import verify_image

POSITIONS = ("07", "12", "17", "24")
REGISTERS = ("comparison.json", "second-view.json")


def render(images):
    canvas = Image.new("RGB", (960, 600), "#131a21")
    draw = ImageDraw.Draw(canvas)
    metadata = PngImagePlugin.PngInfo()
    white, pale, gold = "#f5f7f8", "#bbcad3", "#f3ce91"

    def label(x, y, text, size, color=white, anchor="lm"):
        draw.text((x, y), text, font=ImageFont.load_default(size), fill=color, anchor=anchor)

    label(28, 36, "Grumpan   /   Two photographs of the same inscription", 28)
    label(932, 36, "Vg 207    ·    SHM 14392", 16, gold, "rm")
    label(28, 94, "Photograph", 17, pale)
    centers = [281 + 186*i for i in range(4)]
    for x, pos in zip(centers, POSITIONS, strict=True):
        label(x, 94, "Position " + pos, 17, pale, "mm")
    for y in (68, 116, 314, 512):
        draw.line((28, y, 932, y), fill="#3c4953")

    for i, (name, path) in enumerate(zip(REGISTERS, images, strict=True)):
        reg = json.loads((DATA / name).read_bytes())
        source, items = reg["candidate_image"], reg["candidates"]
        verify_image(path, source, items, "RGB")
        rects = {item["form_id"]: item["rect_xyxy"] for item in items}
        if len(items) != 4 or set(rects) != {"VG207-R-" + p for p in POSITIONS}:
            raise ValueError("expected four Grumpan positions")
        y = 215 + 198*i
        year = source["date"][:4]
        label(28, y - 15, year, 28, gold)
        label(28, y + 18, source["credit"].split(",")[0], 16)
        metadata.add_text(year, " | ".join((source["credit"], source["url"], source["license"])))
        with Image.open(path) as image:
            for x, pos in zip(centers, POSITIONS, strict=True):
                crop = image.crop(rects["VG207-R-" + pos])
                if crop.width > 180 or crop.height > 190:
                    raise ValueError("crop exceeds display cell")
                canvas.paste(crop, (x - crop.width//2, y - crop.height//2))

    label(28, 540, "Unscaled crops in the original orientation. Pixel distances need not represent the same physical length.", 17)
    label(28, 570, "CC BY 4.0    ·    Ulf Bruxe / SHM    ·    Bengt A. Lundberg / Swedish National Heritage Board", 16, pale)
    output = BytesIO()
    canvas.save(output, "PNG", pnginfo=metadata)
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", required=True, nargs=2, type=Path, metavar=("BRUXE", "LUNDBERG"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    figure = render(args.images)
    path = DATA / "views.png"
    if args.check:
        if path.read_bytes() != figure:
            raise SystemExit("views.png differs from the registered crops or layout")
    else:
        path.write_bytes(figure)
