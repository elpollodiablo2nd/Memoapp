#!/usr/bin/env python3
"""Generate Memoapp launcher PNG mipmaps (pure stdlib) from the 7x7 pixel Mistral M."""
import os
import struct
import zlib

ROWS = [
    ("#######", (0xFF, 0xD8, 0x00)),
    ("#..#..#", (0xFF, 0xD8, 0x00)),
    ("#..#..#", (0xFF, 0xAF, 0x00)),
    (".#####.", (0xFF, 0x82, 0x05)),
    (".#.#.#.", (0xFA, 0x50, 0x0F)),
    ("###.###", (0xE1, 0x05, 0x00)),
]
BG = (0x15, 0x0C, 0x24)
DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
OUT = os.path.join(os.path.dirname(__file__), "launcher")


def write_png(path, size, round_mask):
    px = [[BG + (255,) for _ in range(size)] for _ in range(size)]
    margin = size // 7  # 7x7 grid scaled to ~6/7 of the icon, centered
    cell = (size - 2 * margin) / 7.0
    for gy, (row, color) in enumerate(ROWS):
        for gx, ch in enumerate(row):
            if ch != "#":
                continue
            x0 = int(round(margin + gx * cell))
            x1 = int(round(margin + (gx + 1) * cell))
            y0 = int(round(margin + gy * cell))
            y1 = int(round(margin + (gy + 1) * cell))
            for y in range(y0, y1):
                for x in range(x0, x1):
                    px[y][x] = color + (255,)
    if round_mask:
        cx = cy = (size - 1) / 2.0
        r = size / 2.0
        for y in range(size):
            for x in range(size):
                if (x - cx) ** 2 + (y - cy) ** 2 > r * r:
                    px[y][x] = (0, 0, 0, 0)

    raw = b"".join(b"\x00" + b"".join(struct.pack("4B", *p) for p in row) for row in px)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


for density, size in DENSITIES.items():
    d = os.path.join(OUT, "mipmap-" + density)
    os.makedirs(d, exist_ok=True)
    write_png(os.path.join(d, "ic_launcher.png"), size, False)
    write_png(os.path.join(d, "ic_launcher_round.png"), size, True)
    print("wrote", d, size)
