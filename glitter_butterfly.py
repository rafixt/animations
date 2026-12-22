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
import termios
import time

FPS = 24
BLUES = [(40, 90, 255), (70, 140, 255), (120, 200, 255), (190, 230, 255)]



def draw_signature(out):
    """White RAFIxT box in the bottom-right corner."""
    term = shutil.get_terminal_size((80, 24))
    box = ["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]
    x = max(1, term.columns - len(box[0]))
    y = max(1, term.lines - 3)
    seq = "".join(
        f"\033[{y + i};{x}H\033[38;2;255;255;255m{line}"
        for i, line in enumerate(box))
    out.write((seq + "\033[0m").encode("utf-8"))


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
    # Wing points are fixed once, so the wings do not flicker.
    wing_points = []
    for _ in range(650):
        ang = rng.random() * math.tau
        rad = math.sqrt(rng.random())
        wing_points.append((abs(math.cos(ang)) * rad,
                            math.sin(ang) * rad, rad))

    out = sys.stdout.buffer
    is_tty = sys.stdout.isatty()
    saved_tty = None
    if is_tty:
        try:
            saved_tty = termios.tcgetattr(sys.stdin.fileno())
            attrs = termios.tcgetattr(sys.stdin.fileno())
            attrs[3] &= ~termios.ECHO
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, attrs)
        except Exception:
            saved_tty = None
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
            wing_w_full = min(cols * 0.30, 17)
            margin = wing_w_full + 3
            bx = cols / 2 + math.sin(t * 0.45) * max(0, cols / 2 - margin)
            by = rows * (0.50 + 0.14 * math.sin(t * 0.9 + 1.2))
            flap = abs(math.sin(t * 7))            # 0 closed, 1 open
            wing_w = wing_w_full * (0.30 + 0.70 * flap)
            wing_h = min(rows * 0.34, wing_w_full * 1.15)

            trail.append((bx, by, t))
            trail = [p for p in trail if t - p[2] < 2.2]
            for tx, ty, born in trail:
                age = t - born
                if rng.random() < 0.5:
                    put(tx + rng.uniform(-2, 2), ty + rng.uniform(-1, 1.5),
                        "✦" if age < 0.8 else "·",
                        BLUES[min(3, int(age * 2))])

            # Wings: upper pair bigger, lower pair smaller.
            for side in (-1, 1):
                for ux, uy, rad in wing_points:
                    x = bx + side * (1.5 + ux * wing_w)
                    y = by - ux * wing_h * 0.38 + uy * wing_h * 0.42
                    shade = 3 if rad > 0.85 else min(2, int(rad * 3))
                    put(x, y, "●" if rad > 0.7 else "·", BLUES[shade])
                for ux, uy, rad in wing_points[::2]:
                    x = bx + side * (1.5 + ux * wing_w * 0.72)
                    y = by + 1.5 + abs(uy) * wing_h * 0.38 + ux * wing_h * 0.18
                    put(x, y, "·", BLUES[1])

            # Body, head and antennae.
            for i in range(-2, 4):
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
            if is_tty:
                draw_signature(out)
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
        if saved_tty is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, saved_tty)
        if is_tty:
            out.write(b"\033[?25h\033[?1049l")
            out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
