#!/usr/bin/env python3
"""Compose an original photo above a processed artwork on a vertical canvas."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageOps


def parse_bands(value: str, image_height: int) -> list[tuple[int, int]]:
    bands: list[tuple[int, int]] = []
    for item in value.split(","):
        try:
            start_text, end_text = item.split(":", 1)
            start, end = int(start_text), int(end_text)
        except ValueError as exc:
            raise ValueError(f"invalid band {item!r}; expected START:END") from exc
        if start < 0 or end <= start or end > image_height:
            raise ValueError(
                f"band {item!r} is outside processed image height {image_height}"
            )
        bands.append((start, end))
    if not bands:
        raise ValueError("at least one processed band is required")
    return bands


def sample_background(image: Image.Image) -> tuple[int, int, int]:
    rgb = image.convert("RGB")
    w, h = rgb.size
    corners = [
        rgb.getpixel((0, 0)),
        rgb.getpixel((w - 1, 0)),
        rgb.getpixel((0, h - 1)),
        rgb.getpixel((w - 1, h - 1)),
    ]
    return tuple(round(sum(pixel[channel] for pixel in corners) / 4) for channel in range(3))


def fit_original(
    image: Image.Image, size: tuple[int, int], center_y: float
) -> Image.Image:
    return ImageOps.fit(
        ImageOps.exif_transpose(image).convert("RGB"),
        size,
        method=Image.Resampling.LANCZOS,
        centering=(0.5, center_y),
    )


def fit_processed(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")
    background = Image.new("RGB", size, sample_background(image))
    contained = ImageOps.contain(image, size, method=Image.Resampling.LANCZOS)
    left = (size[0] - contained.width) // 2
    top = (size[1] - contained.height) // 2
    background.paste(contained, (left, top))
    return background


def reflow_processed(
    image: Image.Image, size: tuple[int, int], bands: list[tuple[int, int]]
) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")
    total_source_height = sum(end - start for start, end in bands)
    target_heights: list[int] = []
    remaining = size[1]
    for index, (start, end) in enumerate(bands):
        if index == len(bands) - 1:
            height = remaining
        else:
            height = round(size[1] * (end - start) / total_source_height)
            remaining -= height
        target_heights.append(height)

    panel = Image.new("RGB", size, sample_background(image))
    y = 0
    for (start, end), target_height in zip(bands, target_heights):
        crop = image.crop((0, start, image.width, end))
        crop = crop.resize((size[0], target_height), Image.Resampling.LANCZOS)
        panel.paste(crop, (0, y))
        y += target_height
    return panel


def save_image(image: Image.Image, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() in {".jpg", ".jpeg"}:
        image.save(output, quality=95, subsampling=0, optimize=True)
    else:
        image.save(output)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place an original photo above its processed artwork."
    )
    parser.add_argument("original", type=Path)
    parser.add_argument("processed", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, default=1242)
    parser.add_argument("--height", type=int, default=1656)
    parser.add_argument("--split-y", type=int, default=828)
    parser.add_argument("--photo-center-y", type=float, default=0.5)
    parser.add_argument(
        "--processed-bands",
        help="Comma-separated full-width crops as START:END, compacted into the lower panel.",
    )
    parser.add_argument("--divider-height", type=int, default=6)
    parser.add_argument("--divider-color", default="#244e95")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.width <= 0 or args.height <= 0:
        parser.error("canvas dimensions must be positive")
    if args.split_y <= 0 or args.split_y >= args.height:
        parser.error("split-y must be inside the canvas")
    if not 0 <= args.photo_center_y <= 1:
        parser.error("photo-center-y must be between 0 and 1")
    if args.divider_height < 0:
        parser.error("divider-height cannot be negative")

    with Image.open(args.original) as original_image, Image.open(args.processed) as processed_image:
        top_size = (args.width, args.split_y)
        bottom_size = (args.width, args.height - args.split_y)
        top = fit_original(original_image, top_size, args.photo_center_y)
        try:
            bands = (
                parse_bands(args.processed_bands, processed_image.height)
                if args.processed_bands
                else None
            )
        except ValueError as exc:
            parser.error(str(exc))
        bottom = (
            reflow_processed(processed_image, bottom_size, bands)
            if bands
            else fit_processed(processed_image, bottom_size)
        )

    canvas = Image.new("RGB", (args.width, args.height))
    canvas.paste(top, (0, 0))
    canvas.paste(bottom, (0, args.split_y))
    if args.divider_height:
        half = args.divider_height // 2
        divider = Image.new("RGB", (args.width, args.divider_height), args.divider_color)
        canvas.paste(divider, (0, args.split_y - half))
    save_image(canvas, args.output)
    print(f"saved {args.output} ({args.width}x{args.height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
