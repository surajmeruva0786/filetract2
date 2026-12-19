"""Generate paired English invoice images and split manifests."""

import argparse
from dataclasses import dataclass
from datetime import date, timedelta
from io import BytesIO
import json
import math
from pathlib import Path
from random import Random

import numpy as np
import PIL
from PIL import Image, ImageDraw, ImageFilter, ImageFont


WIDTH, HEIGHT = 960, 840
PATCH_SIZE = 128
FIELDS = ("number", "date", "vendor")


@dataclass(frozen=True)
class Layout:
    name: str
    margin: int
    top: int
    title_anchor: str
    field_order: tuple[int, int, int]
    columns: tuple[int, int, int]
    items: int
    table_style: str
    total_anchor: str


LAYOUTS = (
    Layout("ledger", 56, 48, "lt", (2, 0, 1), (400, 535, 670), 5, "grid", "rt"),
    Layout("receipt", 110, 42, "mt", (0, 1, 2), (330, 425, 535), 3, "rule", "mt"),
    Layout("dispatch", 50, 80, "rt", (1, 0, 2), (420, 560, 710), 4, "stripe", "lt"),
    Layout("supply", 78, 120, "lt", (0, 2, 1), (355, 485, 625), 4, "rule", "rt"),
    Layout("services", 96, 70, "rt", (2, 1, 0), (350, 455, 575), 5, "rule", "lt"),
    Layout("counter", 132, 55, "mt", (1, 2, 0), (300, 410, 520), 3, "stripe", "rt"),
    Layout("statement", 60, 136, "mt", (0, 1, 2), (408, 540, 680), 5, "grid", "lt"),
    Layout("wholesale", 40, 48, "lt", (1, 2, 0), (445, 600, 750), 6, "stripe", "rt"),
    Layout("consulting", 84, 92, "rt", (0, 1, 2), (370, 472, 598), 3, "grid", "mt"),
    Layout("packing", 58, 105, "lt", (2, 0, 1), (380, 500, 645), 5, "rule", "lt"),
    Layout("retail", 120, 130, "mt", (2, 1, 0), (305, 405, 530), 4, "grid", "rt"),
    Layout("order", 65, 50, "rt", (0, 2, 1), (385, 535, 690), 6, "stripe", "mt"),
)

PRODUCTS = (
    "Binder clips", "Index cards", "Packing tape", "Archive boxes",
    "Desk folders", "Paper rolls", "Label sheets", "Writing pads",
)


def split_layouts(seed: int) -> dict[str, list[Layout]]:
    layouts = list(LAYOUTS)
    Random(f"filetract/layouts/{seed}").shuffle(layouts)
    return {"train": layouts[:8], "validation": layouts[8:10], "test": layouts[10:]}


def render_invoice(layout: Layout, source_id: str, seed: int) -> tuple[Image.Image, dict]:
    rng = Random(seed)
    image = Image.new("L", (WIDTH, HEIGHT), 255)
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.load_default(size=42)
    body_font = ImageFont.load_default(size=rng.choice((22, 24, 26)))
    left, right = layout.margin, WIDTH - layout.margin
    lines = []

    def line(parts: tuple[str, ...], positions: tuple[int, ...], y: int,
             font: ImageFont.FreeTypeFont = body_font, anchor: str = "lt") -> None:
        spans = []
        for value, x in zip(parts, positions, strict=True):
            box = draw.textbbox((x, y), value, font=font, anchor=anchor)
            draw.text((x, y), value, font=font, anchor=anchor, fill=25)
            spans.append({"text": value, "box": list(box)})
        lines.append({"text": " ".join(parts), "spans": spans})

    def anchor_x(anchor: str) -> int:
        return {"lt": left, "mt": WIDTH // 2, "rt": right}[anchor]

    number = f"INV-{source_id.upper()}"
    written_date = (date(2026, 1, 1) + timedelta(days=rng.randrange(365))).isoformat()
    vendor = f"Example Supply {rng.randrange(1000, 10000)}"
    values = (number, written_date, vendor)
    labels = ("Invoice Number", "Invoice Date", "Vendor")
    line(("INVOICE",), (anchor_x(layout.title_anchor),), layout.top, title_font,
         layout.title_anchor)
    for index, field in enumerate(layout.field_order):
        line((f"{labels[field]}: {values[field]}",), (left,), layout.top + 70 + 37 * index)

    table_top = layout.top + 193
    row_height = 43
    positions = (left + 10, *(left + offset for offset in layout.columns))
    if layout.table_style == "stripe":
        for row in range(0, layout.items + 1, 2):
            top = table_top + row * row_height
            draw.rectangle((left, top, right, top + row_height - 1), fill=237)
    if layout.table_style == "grid":
        bottom = table_top + (layout.items + 1) * row_height
        draw.rectangle((left, table_top, right, bottom), outline=175)
        for x in positions[1:]:
            draw.line((x - 8, table_top, x - 8, bottom), fill=175)
    draw.line((left, table_top + row_height, right, table_top + row_height), fill=150)
    line(("Description", "Qty", "Unit", "Amount"), positions, table_top + 10)
    total = 0
    for row, product in enumerate(rng.sample(PRODUCTS, layout.items), start=1):
        quantity = rng.randint(1, 9)
        unit_price = rng.randrange(350, 9500, 25)
        amount = unit_price * quantity
        total += amount
        line((product, str(quantity), money(unit_price), money(amount)), positions,
             table_top + row * row_height + 10)
    total_text = f"INR {money(total)}"
    line((f"Total Due: {total_text}",), (anchor_x(layout.total_anchor),),
         table_top + (layout.items + 1) * row_height + 30, anchor=layout.total_anchor)
    return image, {
        "text": "\n".join(row["text"] for row in lines),
        "lines": lines,
        "fields": {**dict(zip(FIELDS, values, strict=True)), "total_due": total_text},
    }


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def degrade(clean: Image.Image, seed: int, severity: int) -> tuple[Image.Image, dict]:
    rng = np.random.default_rng(seed)
    blur = round(float(rng.uniform(0.3, 0.7) + 0.6 * severity), 4)
    noise = round(float(rng.uniform(2, 4) + 4 * severity), 4)
    shading = round(float(rng.uniform(10, 22) + 19 * severity), 4)
    angle = round(float(rng.uniform(0, 2 * math.pi)), 4)
    quality = int(rng.integers(72, 90)) - 22 * severity
    width, height = clean.size
    x = np.linspace(-1, 1, width)[None, :]
    y = np.linspace(-1, 1, height)[:, None]
    phase = (x * math.cos(angle) + y * math.sin(angle)) * math.pi / 2
    shadow = shading * (1 + np.sin(phase)) / 2
    pixels = np.asarray(clean.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float64)
    pixels = pixels - shadow + rng.normal(0, noise, size=pixels.shape)
    encoded = BytesIO()
    Image.fromarray(np.rint(pixels).clip(0, 255).astype(np.uint8)).save(
        encoded, format="JPEG", quality=quality
    )
    encoded.seek(0)
    with Image.open(encoded) as decoded:
        degraded = decoded.copy()
    return degraded, {
        "seed": seed,
        "severity": ("mild", "moderate", "severe")[severity],
        "gaussian_blur_radius": blur,
        "gaussian_noise_stddev": noise,
        "illumination_amplitude": shading,
        "illumination_angle_radians": angle,
        "jpeg_quality": quality,
    }


def patch_boxes(clean: Image.Image, ground_truth: dict, count: int, seed: int):
    rng = Random(seed)
    spans = [span["box"] for row in ground_truth["lines"] for span in row["spans"]]
    seen = set()
    for _ in range(count * 100):
        left, top, right, bottom = rng.choice(spans)
        x = rng.randint(left, right) - rng.randrange(32, 97)
        y = (top + bottom) // 2 - rng.randrange(32, 97)
        x = min(max(x, 0), clean.width - PATCH_SIZE)
        y = min(max(y, 0), clean.height - PATCH_SIZE)
        box = (x, y, x + PATCH_SIZE, y + PATCH_SIZE)
        if box in seen or np.mean(np.asarray(clean.crop(box)) < 128) < 0.01:
            continue
        seen.add(box)
        yield box
        if len(seen) == count:
            return
    raise RuntimeError(f"Could not sample {count} text-containing patches")


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_manifest(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record) + "\n")


def generate(output: Path, seed: int, train_per_layout: int = 5,
             eval_per_layout: int = 15, patches_per_variant: int = 4) -> dict:
    if min(train_per_layout, eval_per_layout, patches_per_variant) < 1:
        raise ValueError("Page and patch counts must be positive")
    # Assign every source before rendering any pages, variants or patches.
    splits = split_layouts(seed)
    sources = {
        split: [
            (layout, index, f"{layout.name}-{index + 1:04d}")
            for layout in layouts
            for index in range(train_per_layout if split == "train" else eval_per_layout)
        ]
        for split, layouts in splits.items()
    }
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Output directory must be empty: {output}")
    output.mkdir(parents=True, exist_ok=True)
    metadata = {
        "schema_version": 1,
        "seed": seed,
        "image_size": [WIDTH, HEIGHT],
        "patch_size": PATCH_SIZE,
        "pillow_version": PIL.__version__,
        "numpy_version": np.__version__,
        "splits": {},
    }
    for split, source_pages in sources.items():
        pages, patches = [], []
        for layout, index, source_id in source_pages:
            key = f"filetract/{seed}/{source_id}"
            render_seed = Random(f"{key}/render").getrandbits(64)
            clean, ground_truth = render_invoice(layout, source_id, render_seed)
            folder = Path(split) / source_id
            (output / folder).mkdir(parents=True)
            clean_path = folder / "clean.png"
            truth_path = folder / "ground_truth.json"
            clean.save(output / clean_path)
            write_json(output / truth_path, ground_truth)
            page = {
                "source_id": source_id,
                "layout_family": layout.name,
                "split": split,
                "render_seed": render_seed,
                "clean_path": clean_path.as_posix(),
                "ground_truth_path": truth_path.as_posix(),
            }
            for variant in range(2 if split == "train" else 1):
                variant_id = f"{source_id}-v{variant + 1}"
                variant_key = f"{key}/{variant_id}"
                degradation_seed = Random(f"{variant_key}/degrade").getrandbits(64)
                degraded, parameters = degrade(clean, degradation_seed, (index + variant) % 3)
                degraded_path = folder / f"{variant_id}.png"
                degraded.save(output / degraded_path)
                pages.append({
                    **page, "variant_id": variant_id, "degraded_path": degraded_path.as_posix(),
                    "degradation": parameters,
                })
                if split == "train":
                    patch_seed = Random(f"{variant_key}/patches").getrandbits(64)
                    boxes = patch_boxes(clean, ground_truth, patches_per_variant, patch_seed)
                    for patch_index, box in enumerate(boxes, start=1):
                        patch_id = f"{variant_id}-p{patch_index:03d}"
                        patch_clean = folder / f"{patch_id}-clean.png"
                        patch_degraded = folder / f"{patch_id}-degraded.png"
                        clean.crop(box).save(output / patch_clean)
                        degraded.crop(box).save(output / patch_degraded)
                        patches.append({
                            "patch_id": patch_id, "variant_id": variant_id,
                            "source_id": source_id, "layout_family": layout.name,
                            "split": split, "box": list(box), "patch_seed": patch_seed,
                            "clean_path": patch_clean.as_posix(),
                            "degraded_path": patch_degraded.as_posix(),
                        })
        page_manifest = f"{split}_pages.jsonl"
        write_manifest(output / page_manifest, pages)
        metadata["splits"][split] = {
            "layout_families": [layout.name for layout in splits[split]],
            "source_pages": len(source_pages),
            "page_pairs": len(pages),
            "patch_pairs": len(patches),
            "page_manifest": page_manifest,
        }
        if patches:
            patch_manifest = f"{split}_patches.jsonl"
            write_manifest(output / patch_manifest, patches)
            metadata["splits"][split]["patch_manifest"] = patch_manifest
    write_json(output / "dataset.json", metadata)
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--seed", type=int, default=1729)
    parser.add_argument("--train-per-layout", type=int, default=5)
    parser.add_argument("--eval-per-layout", type=int, default=15)
    parser.add_argument("--patches-per-variant", type=int, default=4)
    args = parser.parse_args()
    try:
        metadata = generate(args.output, args.seed, args.train_per_layout,
                            args.eval_per_layout, args.patches_per_variant)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
