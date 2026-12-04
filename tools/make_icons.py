#!/usr/bin/env python3
"""Generate the Memoapp launcher icon: pixel notepad with a yellow check on the
Mistral night background. Outputs PNG mipmaps, the adaptive-icon vector XML,
and notepad.svg (used for favicon + header logo)."""
import os
import struct
import zlib

INK = "#000000"
CREAM = "#FFFAEB"
YELLOW = "#FFD800"
RED = "#E10500"
AMBER = "#FFAF00"
ORANGE = "#FF8205"
NIGHT = "#150C24"

# 16x16 pixel map. Page with ink border, two text lines, chunky yellow check
# with a red offset shadow.
PAGE = [(c, r) for r in range(1, 15) for c in range(2, 14)]
BORDER = [(c, 1) for c in range(2, 14)] + [(c, 14) for c in range(2, 14)] + \
         [(2, r) for r in range(1, 15)] + [(13, r) for r in range(1, 15)]
LINE1 = [(c, 3) for c in range(5, 10)]          # amber
LINE2 = [(c, 5) for c in range(5, 10)]          # orange
CHECK = [(5, 8), (5, 9), (6, 9), (6, 10), (7, 10), (7, 11), (8, 11), (8, 12),
         (9, 10), (9, 11), (10, 9), (10, 10), (11, 8), (11, 9)]  # yellow
SHADOW = [(c + 1, r + 1) for c, r in CHECK]     # red

LAYERS = [
    (PAGE, ORANGE), (LINE1, CREAM), (LINE2, AMBER),
    (SHADOW, RED), (CHECK, YELLOW), (BORDER, INK),
]

DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
OUT = os.path.join(os.path.dirname(__file__), "launcher")
ROOT = os.path.join(os.path.dirname(__file__), "..")


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def cells():
    m = {}
    for layer, color in LAYERS:
        for cell in layer:
            m[cell] = color
    return m


def write_png(path, size, round_mask, bg):
    m = cells()
    px = [[hexrgb(bg) + (255,) for _ in range(size)] for _ in range(size)]
    cell = size / 16.0
    for (c, r), color in m.items():
        x0, x1 = int(round(c * cell)), int(round((c + 1) * cell))
        y0, y1 = int(round(r * cell)), int(round((r + 1) * cell))
        for y in range(y0, y1):
            for x in range(x0, x1):
                px[y][x] = hexrgb(color) + (255,)
    if round_mask:
        cx = cy = (size - 1) / 2.0
        rad = size / 2.0
        for y in range(size):
            for x in range(size):
                if (x - cx) ** 2 + (y - cy) ** 2 > rad * rad:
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


def rects_by_color():
    by = {}
    for (c, r), color in cells().items():
        by.setdefault(color, []).append((c, r))
    return by


def write_svg(path):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">']
    for color, rects in rects_by_color().items():
        d = " ".join("M%d,%dh1v1h-1z" % (c, r) for c, r in rects)
        parts.append('<path d="%s" fill="%s"/>' % (d, color))
    parts.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts) + "\n")


def write_vector(path):
    scale = 108.0 / 16.0
    parts = ['<vector xmlns:android="http://schemas.android.com/apk/res/android"',
             '    android:width="108dp"',
             '    android:height="108dp"',
             '    android:viewportWidth="108"',
             '    android:viewportHeight="108">',
             '    <group android:scaleX="%s" android:scaleY="%s">' % (scale, scale)]
    for color, rects in rects_by_color().items():
        d = " ".join("M%d,%dh1v1h-1z" % (c, r) for c, r in rects)
        parts.append('        <path android:pathData="%s" android:fillColor="%s"/>' % (d, color))
    parts.append('    </group>')
    parts.append("</vector>")
    with open(path, "w") as f:
        f.write("\n".join(parts) + "\n")


for density, size in DENSITIES.items():
    d = os.path.join(OUT, "mipmap-" + density)
    os.makedirs(d, exist_ok=True)
    write_png(os.path.join(d, "ic_launcher.png"), size, False, NIGHT)
    write_png(os.path.join(d, "ic_launcher_round.png"), size, True, NIGHT)
    print("wrote", d, size)

write_png(os.path.join(OUT, "preview.png"), 256, False, NIGHT)
write_svg(os.path.join(ROOT, "notepad.svg"))
write_vector(os.path.join(OUT, "ic_launcher_foreground.xml"))
print("wrote notepad.svg + ic_launcher_foreground.xml + preview.png")
