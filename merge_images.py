#!/usr/bin/env python3
"""Merge multiple images into one — stack, grid, or blend composite."""

import argparse
import math
import sys
from pathlib import Path

from PIL import Image
import numpy as np


MODE_ALIASES = {
    "h": "horizontal", "horizontal": "horizontal",
    "v": "vertical",   "vertical":   "vertical",
    "g": "grid",       "grid":       "grid",
    "b": "blend",      "blend":      "blend",
    "a": "add",        "add":        "add",
}


def apply_blend(base: np.ndarray, top: np.ndarray, mode: str) -> np.ndarray:
    """Blend two RGBA float32 arrays [0,1]. Returns RGBA float32."""
    a = base[..., :3]
    b = top[..., :3]

    if mode == "blend":
        # Alpha-weighted composite: top over base
        alpha_b = top[..., 3:4]
        rgb = a * (1.0 - alpha_b) + b * alpha_b
    elif mode == "add":
        rgb = np.clip(a + b, 0.0, 1.0)
    else:
        raise ValueError(f"Unknown blend mode: {mode}")

    alpha = np.maximum(base[..., 3:], top[..., 3:])
    return np.concatenate([rgb, alpha], axis=-1)


def stack_vertical(images: list[Image.Image]) -> Image.Image:
    max_w = max(img.width for img in images)
    total_h = sum(img.height for img in images)
    canvas = Image.new("RGBA", (max_w, total_h), (0, 0, 0, 0))
    y = 0
    for img in images:
        canvas.paste(img, (0, y))
        y += img.height
    return canvas


def stack_horizontal(images: list[Image.Image]) -> Image.Image:
    total_w = sum(img.width for img in images)
    max_h = max(img.height for img in images)
    canvas = Image.new("RGBA", (total_w, max_h), (0, 0, 0, 0))
    x = 0
    for img in images:
        canvas.paste(img, (x, 0))
        x += img.width
    return canvas


def stack_grid(images: list[Image.Image], cols: int | None = None, rows: int | None = None) -> Image.Image:
    n = len(images)
    if cols is None and rows is None:
        cols = math.ceil(math.sqrt(n))
        rows = math.ceil(n / cols)
    elif cols is None:
        cols = math.ceil(n / rows)
    elif rows is None:
        rows = math.ceil(n / cols)
    cell_w = max(img.width for img in images)
    cell_h = max(img.height for img in images)
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (0, 0, 0, 0))
    for i, img in enumerate(images):
        col, row = i % cols, i // cols
        canvas.paste(img, (col * cell_w, row * cell_h))
    return canvas


def composite_images(images: list[Image.Image], mode: str) -> Image.Image:
    max_w = max(img.width for img in images)
    max_h = max(img.height for img in images)

    arrays = [
        np.asarray(img.resize((max_w, max_h), Image.LANCZOS), dtype=np.float32) / 255.0
        for img in images
    ]

    result = arrays[0]
    for arr in arrays[1:]:
        result = apply_blend(result, arr, mode)

    return Image.fromarray(np.clip(result * 255.0, 0, 255).astype(np.uint8), "RGBA")


def save_image(img: Image.Image, output: str) -> None:
    if Path(output).suffix.lower() in (".jpg", ".jpeg"):
        img.convert("RGB").save(output)
    else:
        img.save(output)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge multiple images into one.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Modes:\n"
            "  vertical   / v  Stack top-to-bottom (default)\n"
            "  horizontal / h  Stack left-to-right\n"
            "  grid [NxM] / g  Arrange in an N\u00d7M grid (auto-square if omitted)\n"
            "  blend      / b  Alpha composite overlay\n"
            "  add        / a  Additive blend\n"
        ),
    )
    parser.add_argument("files", nargs="+", help="Input image files (any Pillow-supported format)")
    parser.add_argument("-o", "--output", default="merged.jpg", help="Output file (default: merged.jpg)")
    parser.add_argument(
        "-m", "--mode",
        nargs="+",
        default=["vertical"],
        metavar=("MODE", "NxM"),
        help="Merge mode: vertical/v, horizontal/h, grid [NxM]/g, blend/b, add/a (default: vertical)",
    )
    args = parser.parse_args()

    mode_args = args.mode
    mode = MODE_ALIASES.get(mode_args[0].lower())
    if mode is None:
        print(f"Unknown mode {mode_args[0]!r}. Choose from: {', '.join(MODE_ALIASES)}", file=sys.stderr)
        sys.exit(1)

    grid_cols = grid_rows = None
    if mode == "grid" and len(mode_args) > 1:
        try:
            parts = mode_args[1].lower().split("x")
            if len(parts) != 2:
                raise ValueError
            grid_cols, grid_rows = int(parts[0]), int(parts[1])
            if grid_cols < 1 or grid_rows < 1:
                raise ValueError
        except ValueError:
            print(f"Grid dimensions must be ColsxRows (e.g. 2x3), got {mode_args[1]!r}", file=sys.stderr)
            sys.exit(1)
    elif mode != "grid" and len(mode_args) > 1:
        print(f"Unexpected argument {mode_args[1]!r} for mode {mode!r}", file=sys.stderr)
        sys.exit(1)

    images = []
    for path in args.files:
        try:
            images.append(Image.open(path).convert("RGBA"))
        except Exception as e:
            print(f"Error loading {path!r}: {e}", file=sys.stderr)
            sys.exit(1)

    if len(images) < 2:
        print("Need at least 2 images.", file=sys.stderr)
        sys.exit(1)

    if mode == "vertical":
        result = stack_vertical(images)
    elif mode == "horizontal":
        result = stack_horizontal(images)
    elif mode == "grid":
        result = stack_grid(images, cols=grid_cols, rows=grid_rows)
    else:
        result = composite_images(images, mode)

    save_image(result, args.output)
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
