#!/usr/bin/env python3
"""Render PDF figures to PNG and assemble side-by-side comparison grids."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont


def load_image(path: Path, scale: float = 3.0, page_num: int = 1) -> Image.Image:
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")
    if path.suffix.lower() == ".pdf":
        doc = fitz.open(str(path))
        try:
            index = max(0, min(len(doc) - 1, page_num - 1))
            pix = doc[index].get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
            return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        finally:
            doc.close()
    return Image.open(path).convert("RGB")


def get_label_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = (
        "/System/Library/Fonts/Supplemental/Avenir.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    )
    for fp in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def compose_grid(
    items: list[tuple[str, Image.Image]],
    cols: int = 2,
    padding: int = 24,
    banner_height: int = 44,
    bg_color: tuple[int, int, int] = (245, 246, 248),
) -> Image.Image:
    if not items:
        raise ValueError("No panels supplied to compose_grid.")
    cols = max(1, min(cols, len(items)))
    rows = math.ceil(len(items) / cols)

    cell_w = max(img.width for _, img in items)
    cell_h = max(img.height for _, img in items)
    canvas_w = padding + cols * (cell_w + padding)
    canvas_h = padding + rows * (cell_h + banner_height + padding)

    canvas = Image.new("RGB", (canvas_w, canvas_h), bg_color)
    draw = ImageDraw.Draw(canvas)
    font = get_label_font(22)

    for idx, (label, img) in enumerate(items):
        row = idx // cols
        col = idx % cols
        x = padding + col * (cell_w + padding)
        y = padding + row * (cell_h + banner_height + padding)

        # 绘制顶部标签栏和面板白底框
        draw.rectangle([x, y, x + cell_w, y + banner_height], fill=(31, 85, 97))
        draw.text((x + 14, y + 10), label, fill=(255, 255, 255), font=font)
        draw.rectangle([x, y + banner_height, x + cell_w, y + banner_height + cell_h], fill=(255, 255, 255))

        ratio = min(cell_w / img.width, cell_h / img.height)
        new_w = max(1, int(img.width * ratio))
        new_h = max(1, int(img.height * ratio))
        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        ox = x + (cell_w - new_w) // 2
        oy = y + banner_height + (cell_h - new_h) // 2
        canvas.paste(resized, (ox, oy))

    return canvas


def cmd_render(args: argparse.Namespace) -> None:
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = load_image(Path(args.input), scale=args.scale, page_num=args.page)
    img.save(out_path, format="PNG")
    print(f"Saved {out_path} ({img.width}x{img.height})")


def cmd_grid(args: argparse.Namespace) -> None:
    items: list[tuple[str, Image.Image]] = []
    for raw in args.panels:
        if "=" in raw:
            label, path_str = raw.split("=", 1)
        else:
            p = Path(raw)
            label, path_str = p.stem, raw
        items.append((label.strip(), load_image(Path(path_str.strip()), scale=args.scale)))
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    grid = compose_grid(items, cols=args.cols, padding=args.padding)
    grid.save(out_path, format="PNG")
    print(f"Saved {out_path} ({grid.width}x{grid.height}, {len(items)} panels)")


def cmd_compare(args: argparse.Namespace) -> None:
    before_img = load_image(Path(args.before), scale=args.scale)
    after_img = load_image(Path(args.after), scale=args.scale)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    grid = compose_grid(
        [(args.labels[0], before_img), (args.labels[1], after_img)],
        cols=2,
        padding=args.padding,
    )
    grid.save(out_path, format="PNG")
    print(f"Saved {out_path} ({grid.width}x{grid.height})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render PDF figures and compose comparison sheets.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_render = sub.add_parser("render", help="Render a PDF page to PNG.")
    p_render.add_argument("input")
    p_render.add_argument("output")
    p_render.add_argument("--scale", type=float, default=3.0)
    p_render.add_argument("--page", type=int, default=1)
    p_render.set_defaults(func=cmd_render)

    p_grid = sub.add_parser("grid", help="Combine multiple images/PDFs into a labeled grid.")
    p_grid.add_argument("output")
    p_grid.add_argument("panels", nargs="+", help="Panel specs in Label=path form.")
    p_grid.add_argument("--cols", type=int, default=2)
    p_grid.add_argument("--padding", type=int, default=24)
    p_grid.add_argument("--scale", type=float, default=2.0)
    p_grid.set_defaults(func=cmd_grid)

    p_cmp = sub.add_parser("compare", help="Create a side-by-side before/after PNG.")
    p_cmp.add_argument("output")
    p_cmp.add_argument("before")
    p_cmp.add_argument("after")
    p_cmp.add_argument("--labels", nargs=2, default=["Before", "After"])
    p_cmp.add_argument("--padding", type=int, default=24)
    p_cmp.add_argument("--scale", type=float, default=2.0)
    p_cmp.set_defaults(func=cmd_compare)

    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
