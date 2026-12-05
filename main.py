#!/usr/bin/env python3
"""Draw the Cutest Puppy -- u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.

A pure-standard-library program that draws ONE cute cartoon puppy entirely
with code (shapes, pixels, procedural drawing) and writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Style: clean vector cartoon, warm palette (cream fur, honey-brown ears and
eye patch, pink accents), big sparkling eyes, floppy ears, tiny tongue,
soft red bandana with a white heart. Rendered with 2x supersampling and
box downsampling for smooth anti-aliased edges. PNG encoded by hand with
zlib (filter 0 scanlines, RGB).

Deterministic: no randomness, no time, no network, stdlib only.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
SW = SH = W * SS            # supersampled canvas size

# ---------------------------------------------------------------- palette
BG_TOP = (255, 243, 224)    # warm cream
BG_BOTTOM = (255, 213, 178)  # soft peach
GLOW = (255, 250, 238)
FUR = (250, 234, 203)       # cream fur
FUR_LIGHT = (255, 248, 232)  # muzzle / chest highlight
FUR_OUTLINE = (216, 172, 122)
HONEY = (196, 138, 76)      # ears / eye patch
HONEY_DARK = (168, 112, 58)
HONEY_LIGHT = (222, 172, 110)
EYE = (58, 34, 24)          # dark brown eyes
NOSE = (74, 46, 36)
PINK = (244, 148, 168)      # tongue / blush
PINK_DEEP = (228, 110, 138)
BLUSH = (246, 150, 150)
BANDANA = (224, 84, 90)     # soft red
BANDANA_DARK = (198, 62, 70)
WHITE = (255, 255, 255)
SHADOW = (120, 70, 40)

# ---------------------------------------------------------------- canvas
# One flat bytearray, RGB, supersampled resolution.
buf = bytearray(SW * SH * 3)


def _blend_pixel(idx, color, alpha):
    """Blend one RGB pixel at flat byte index idx (0..1 alpha)."""
    inv = 1.0 - alpha
    buf[idx] = int(color[0] * alpha + buf[idx] * inv + 0.5)
    buf[idx + 1] = int(color[1] * alpha + buf[idx + 1] * inv + 0.5)
    buf[idx + 2] = int(color[2] * alpha + buf[idx + 2] * inv + 0.5)


def fill_span(y, x0, x1, color, alpha=1.0):
    """Fill a horizontal span on supersampled row y (1024-space coords).

    One 1024-space row covers SS supersampled rows; all of them are filled
    so no half-height gaps wash the colours out after downsampling.
    """
    x0 = int(x0 * SS)
    x1 = int(x1 * SS)
    if y < 0 or y >= H or x1 <= x0:
        return
    x0 = max(0, x0)
    x1 = min(SW, x1)
    if x1 <= x0:
        return
    n = x1 - x0
    for sy in range(y * SS, (y + 1) * SS):
        base = (sy * SW + x0) * 3
        if alpha >= 1.0:
            buf[base:base + n * 3] = bytes(color) * n
        else:
            for i in range(n):
                _blend_pixel(base + i * 3, color, alpha)


def _row_span_for_ellipse(y, cy, ry, rx):
    """Half-width (in 1024 units) of an ellipse row, or None if outside."""
    dy = (y + 0.5 - cy) / ry
    if abs(dy) >= 1.0:
        return None
    return rx * math.sqrt(1.0 - dy * dy)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, clip=None):
    """Filled ellipse. clip=(ccx, ccy, cr) optionally clips to a circle."""
    y0 = max(0, int(cy - ry))
    y1 = min(H - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        dx = _row_span_for_ellipse(y, cy, ry, rx)
        if dx is None:
            continue
        x0, x1 = cx - dx, cx + dx
        if clip is not None:
            ccx, ccy, cr = clip
            cdx = _row_span_for_ellipse(y, ccy, cr, cr)
            if cdx is None:
                continue
            x0 = max(x0, ccx - cdx)
            x1 = min(x1, ccx + cdx)
        fill_span(y, x0, x1, color, alpha)


def circle(cx, cy, r, color, alpha=1.0, clip=None):
    ellipse(cx, cy, r, r, color, alpha, clip)


def polygon(points, color, alpha=1.0, clip=None):
    """Filled polygon (list of (x, y) in 1024-space), scanline fill."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)))
    edges = []
    n = len(points)
    for i in range(n):
        x1, y1e = points[i]
        x2, y2e = points[(i + 1) % n]
        if y1e != y2e:
            edges.append((x1, y1e, x2, y2e))
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for (x1, y1e, x2, y2e) in edges:
            if (y1e <= yc < y2e) or (y2e <= yc < y1e):
                xs.append(x1 + (yc - y1e) * (x2 - x1) / (y2e - y1e))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0, x1 = xs[i], xs[i + 1]
            if clip is not None:
                ccx, ccy, cr = clip
                cdx = _row_span_for_ellipse(y, ccy, cr, cr)
                if cdx is None:
                    continue
                x0 = max(x0, ccx - cdx)
                x1 = min(x1, ccx + cdx)
            fill_span(y, x0, x1, color, alpha)


def rotated_ellipse_points(cx, cy, rx, ry, angle_deg, steps=72):
    """Boundary points of a rotated ellipse (for polygon fill)."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return pts


def heart_points(cx, cy, size, steps=48):
    """Classic heart curve, size = half-width in 1024 units."""
    pts = []
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        x = 16.0 * math.sin(t) ** 3
        y = (13.0 * math.cos(t) - 5.0 * math.cos(2 * t)
             - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16.0, cy - y * size / 16.0))
    return pts


def heart(cx, cy, size, color, alpha=1.0):
    polygon(heart_points(cx, cy, size), color, alpha)


def thick_bezier(p0, p1, p2, radius, color, alpha=1.0, steps=28):
    """Quadratic bezier drawn as a chain of small filled circles."""
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        circle(x, y, radius, color, alpha)


def paw_print(cx, cy, size, color, alpha=0.22):
    """A small paw print: one big pad + three toe beans."""
    ellipse(cx, cy + size * 0.25, size * 0.55, size * 0.42, color, alpha)
    for dx, dy in ((-0.55, -0.35), (0.0, -0.55), (0.55, -0.35)):
        circle(cx + dx * size, cy + dy * size, size * 0.20, color, alpha)


# ---------------------------------------------------------------- drawing
def draw_background():
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t + 0.5)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t + 0.5)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t + 0.5)
        row = y * SS
        for sy in (row, row + 1):
            base = sy * SW * 3
            buf[base:base + SW * 3] = bytes((r, g, b)) * SW
    # soft glow behind the puppy
    ellipse(512, 480, 440, 440, GLOW, alpha=0.45)
    # faint decorative hearts and paw prints (kept sparse, low alpha)
    heart(138, 168, 26, PINK, alpha=0.30)
    heart(892, 148, 22, PINK, alpha=0.30)
    heart(118, 828, 20, PINK, alpha=0.26)
    heart(906, 812, 24, PINK, alpha=0.26)
    heart(868, 300, 15, PINK, alpha=0.20)
    paw_print(150, 470, 34, HONEY, alpha=0.20)
    paw_print(884, 500, 30, HONEY, alpha=0.18)


def draw_shadow():
    ellipse(512, 958, 285, 26, SHADOW, alpha=0.13)


def draw_ears():
    # outlines first (slightly larger, darker), then the ear itself
    for (cx, ang) in ((222, 20), (802, -20)):
        polygon(rotated_ellipse_points(cx, 430, 100, 218, ang),
                HONEY_DARK, alpha=1.0)
        polygon(rotated_ellipse_points(cx, 430, 92, 208, ang), HONEY)
        polygon(rotated_ellipse_points(cx, 445, 48, 130, ang), HONEY_LIGHT)


def draw_head():
    # thin warm outline, then the face
    ellipse(512, 460, 328, 308, FUR_OUTLINE)
    ellipse(512, 460, 320, 300, FUR)
    # forehead tuft: three little fur spikes
    ellipse(466, 170, 34, 54, FUR)
    ellipse(512, 154, 36, 58, FUR)
    ellipse(558, 170, 34, 54, FUR)
    # honey patch over the right eye, clipped to the head
    head_clip = (512, 460, 318)
    ellipse(648, 372, 158, 122, HONEY, clip=head_clip)


def draw_face():
    # muzzle
    ellipse(512, 592, 172, 112, FUR_LIGHT)
    # blush cheeks
    ellipse(308, 566, 56, 30, BLUSH, alpha=0.42)
    ellipse(716, 566, 56, 30, BLUSH, alpha=0.42)
    # eyes: very big, round, sparkling
    for ex in (395, 629):
        circle(ex, 440, 80, EYE)
        circle(ex - 24, 412, 27, WHITE)      # big sparkle
        circle(ex + 22, 466, 11, WHITE)      # small sparkle
        circle(ex - 6, 428, 8, (120, 80, 60), alpha=0.55)  # warm glint
    # nose: soft rounded triangle, slightly narrower and rounder
    polygon([(474, 548), (550, 548), (540, 574), (512, 590), (484, 574)],
            NOSE)
    ellipse(494, 556, 15, 8, WHITE, alpha=0.75)
    # mouth: two gentle curves from the nose down
    thick_bezier((512, 592), (492, 624), (468, 630), 5, NOSE)
    thick_bezier((512, 592), (532, 624), (556, 630), 5, NOSE)
    # tongue: little pink tongue peeking out
    ellipse(512, 668, 44, 56, PINK)
    thick_bezier((512, 640), (512, 672), (512, 700), 3, PINK_DEEP)


def draw_bandana():
    # soft red bandana around the neck, knot + white heart
    polygon([(330, 742), (694, 742), (648, 832), (512, 908), (376, 832)],
            BANDANA)
    circle(512, 792, 32, BANDANA_DARK)
    circle(512, 792, 24, BANDANA)
    heart(512, 852, 26, WHITE, alpha=0.95)


def draw_paws():
    for px in (414, 610):
        ellipse(px, 908, 76, 48, FUR_OUTLINE)
        ellipse(px, 908, 70, 43, FUR)
        # toe lines
        for dx in (-24, 0, 24):
            thick_bezier((px + dx, 884), (px + dx, 902), (px + dx, 918),
                         3, FUR_OUTLINE)


# ---------------------------------------------------------------- output
def downsample():
    """Box-average the 2x supersampled buffer down to 1024x1024 RGB."""
    out = bytearray(W * H * 3)
    for y in range(H):
        sy = y * SS
        for x in range(W):
            sx = x * SS
            r = g = b = 0
            for dy in (0, 1):
                base = ((sy + dy) * SW + sx) * 3
                r += buf[base] + buf[base + 3]
                g += buf[base + 1] + buf[base + 4]
                b += buf[base + 2] + buf[base + 5]
            o = (y * W + x) * 3
            out[o] = (r + 2) >> 2
            out[o + 1] = (g + 2) >> 2
            out[o + 2] = (b + 2) >> 2
    return out


def write_png(path, rgb):
    """Write RGB bytes as a PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_background()
    draw_shadow()
    draw_ears()
    draw_head()
    draw_face()
    draw_bandana()
    draw_paws()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    print(f"wrote {path} ({size} bytes)")


if __name__ == "__main__":
    main()
