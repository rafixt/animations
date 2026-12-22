#!/usr/bin/env python3
"""
Glitter Butterfly - Termux edition.

A blue butterfly flies across the terminal, wings flapping, leaving a
trail of glitter behind it.

    python glitter_butterfly.py

No packages needed - pure Python. Stop with Ctrl + C.
"""

import argparse
import math
import random
import shutil
import sys
import time

FPS = 24
BLUES = [(40, 90, 255), (70, 140, 255), (120, 200, 255), (190, 230, 255)]


def main():
    ap = argparse.ArgumentParser(description="Glitter butterfly in Termux")
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--duration", type=float, default=0,
                    help="stop after this many seconds (0 = loop)")
    ap.add_argument("--frames", type=int, default=0,
                    help="show only this many frames (for testing)")
    args = ap.parse_args()

    term = shutil.get_terminal_size((80, 24))
    cols, rows = term.columns, term.lines
    rng = random.Random(4)
    stars = [(rng.random(), rng.random(), rng.random()) for _ in range(60)]
    trail = []

    out = sys.stdout.buffer
    is_tty = sys.stdout.isatty()
    frame_no = 0
    try:
        if is_tty:
            out.write(b"\033[?1049h\033[?25l")
        start = time.monotonic()
        while True:
            t = time.monotonic() - start
            grid = [[" "] * cols for _ in range(rows)]
            colours = [[None] * cols for _ in range(rows)]

            def put(x, y, ch, colour):
                ix, iy = int(round(x)), int(round(y))
                if 0 <= ix < cols and 0 <= iy < rows:
                    grid[iy][ix] = ch
                    colours[iy][ix] = colour

            for sx, sy, tw in stars:
                if math.sin(t * 2 + tw * 9) > -0.3:
                    put(sx * cols, sy * rows, ".", (80, 90, 150))

            # Flight path: a lazy figure across the screen.
            bx = cols * (0.5 + 0.36 * math.sin(t * 0.45))
            by = rows * (0.45 + 0.22 * math.sin(t * 0.9 + 1.2))
            flap = abs(math.sin(t * 9))            # 0 closed, 1 open
            wing_w = min(cols * 0.20, 16) * (0.35 + 0.65 * flap)
            wing_h = rows * 0.30

            trail.append((bx, by, t))
            trail = [p for p in trail if t - p[2] < 2.2]
            for tx, ty, born in trail:
                age = t - born
                if rng.random() < 0.5:
                    put(tx + rng.uniform(-2, 2), ty + rng.uniform(-1, 1.5),
                        "✦" if age < 0.8 else "·",
                        BLUES[min(3, int(age * 2))])

            # Wings: two ellipse pairs, upper bigger than lower.
            for side in (-1, 1):
                for i in range(420):
                    u = rng.random()
                    v = rng.random()
                    ang = u * math.tau
                    rad = math.sqrt(v)
                    wx = math.cos(ang) * rad * wing_w
                    wy = math.sin(ang) * rad * wing_h * 0.55
                    if side * wx < 0:
                        wx = -wx
                    # Sweep the wing up and out.
                    x = bx + side * (1.5 + abs(wx)) + wx * 0.25
                    y = by - abs(wx) * 0.22 + wy
                    shade = min(3, int(rad * 4))
                    put(x, y, "●" if rad > 0.75 else "·", BLUES[shade])
                for i in range(220):
                    u = rng.random()
                    v = rng.random()
                    ang = u * math.tau
                    rad = math.sqrt(v)
                    wx = abs(math.cos(ang)) * rad * wing_w * 0.7
                    wy = abs(math.sin(ang)) * rad * wing_h * 0.4
                    put(bx + side * (1.5 + wx), by + 1 + wy, "·", BLUES[1])

            # Body, head and antennae.
            for i in range(-3, 5):
                put(bx, by + i * 0.8, "█", (30, 40, 120))
            put(bx, by - 3.4, "●", (30, 40, 120))
            for side in (-1, 1):
                for i in range(1, 5):
                    put(bx + side * i * 0.9, by - 3.4 - i * 0.55,
                        "·", (150, 200, 255))
                put(bx + side * 4.2, by - 5.8, "✦", (190, 230, 255))

            lines = []
            for y in range(rows):
                parts, last = [], None
                for x in range(cols):
                    c = colours[y][x]
                    if c and grid[y][x] != " ":
                        esc = f"\033[38;2;{c[0]};{c[1]};{c[2]}m"
                        if esc != last:
                            parts.append(esc)
                            last = esc
                    parts.append(grid[y][x])
                parts.append("\033[0m")
                lines.append("".join(parts))
            if is_tty:
                out.write(b"\033[H")
            out.write("\r\n".join(lines).encode())
            if not is_tty:
                out.write(b"\n")
            out.flush()
            frame_no += 1
            if args.frames and frame_no >= args.frames:
                break
            if args.duration and t >= args.duration:
                break
            delay = start + frame_no / args.fps - time.monotonic()
            if delay > 0:
                time.sleep(delay)
    except KeyboardInterrupt:
        pass
    finally:
        if is_tty:
            out.write(b"\033[?25h\033[?1049l")
            out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
