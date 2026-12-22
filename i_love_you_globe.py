#!/usr/bin/env python3
"""
I Love You Globe - Termux edition.

A dotted globe forms out of drifting dots and the words "I love you"
in many languages, then slowly rotates. Counters for sentences and
languages climb at the top, like the idea of writing it 22,000 times
until it becomes the world.

    python i_love_you_globe.py

No packages needed - pure Python. Stop with Ctrl + C.
"""

import argparse
import math
import random
import shutil
import sys
import termios
import time

FPS = 20
WORDS = ["I love you", "Bhalobashi", "Te amo", "Je t'aime", "愛してる",
         "사랑해", "Ahibbuk", "Ich liebe dich", "Ti amo", "Eu te amo",
         "Я люблю тебя", "我爱你", "Seni seviyorum", "Kocham cię"]

# Rough continent blobs: (longitude centre, latitude centre, width, height)
LAND = [(-100, 45, 55, 28), (-60, -15, 28, 32), (20, 5, 38, 42),
        (15, 50, 35, 16), (85, 45, 70, 26), (105, 22, 32, 22),
        (134, -25, 30, 16), (47, 28, 24, 16)]


def is_land(lon, lat):
    for cx, cy, w, h in LAND:
        d = ((lon - cx) / w) ** 2 + ((lat - cy) / h) ** 2
        if d < 1:
            return True
    return False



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
    ap = argparse.ArgumentParser(description="I-love-you globe in Termux")
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--duration", type=float, default=0,
                    help="stop after this many seconds (0 = loop)")
    ap.add_argument("--frames", type=int, default=0,
                    help="show only this many frames (for testing)")
    args = ap.parse_args()

    term = shutil.get_terminal_size((80, 24))
    cols, rows = term.columns, term.lines
    rng = random.Random(8)

    # Points on a sphere (Fibonacci distribution).
    points = []
    total = 1400
    for i in range(total):
        y = 1 - (i / (total - 1)) * 2
        radius = math.sqrt(max(0.0, 1 - y * y))
        theta = i * 2.39996
        points.append((math.cos(theta) * radius, y,
                       math.sin(theta) * radius))
    drift = [(rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3))
             for _ in points]
    word_spots = []
    for i in range(16):
        lat = rng.uniform(-55, 65)
        lon = rng.uniform(-180, 180)
        word_spots.append((lon, lat, WORDS[i % len(WORDS)]))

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
            form = max(0.0, min(1.0, t / 5.0))
            form = 1 - (1 - form) ** 3
            grid = [[" "] * cols for _ in range(rows)]
            colours = [[None] * cols for _ in range(rows)]
            cx, cy = cols / 2, rows * 0.52
            scale = min(cols * 0.48, rows * 1.05)
            rot = t * 0.25

            def put(x, y, ch, colour):
                ix, iy = int(round(x)), int(round(y))
                if 0 <= ix < cols and 0 <= iy < rows:
                    grid[iy][ix] = ch
                    colours[iy][ix] = colour

            cos_r, sin_r = math.cos(rot), math.sin(rot)
            drawn = []
            for (px, py, pz), (dx, dy) in zip(points, drift):
                x = px * cos_r + pz * sin_r
                z = -px * sin_r + pz * cos_r
                lon = math.degrees(math.atan2(px, pz))
                lat = math.degrees(math.asin(max(-1, min(1, py))))
                gx = dx + (x - dx) * form
                gy = dy + (py - dy) * form
                drawn.append((z, cx + gx * scale,
                              cy - gy * scale * 0.52, is_land(lon, lat)))
            drawn.sort()
            for z, x, y, land in drawn:
                if z < -0.15 and form > 0.9:
                    continue
                if land:
                    put(x, y, "●", (255, 120, 180))
                else:
                    put(x, y, "·", (70, 110, 200))

            # Words riding on the front of the globe.
            if form > 0.7:
                placed = []
                for lon, lat, word in word_spots:
                    la = math.radians(lat)
                    lo = math.radians(lon) + rot
                    x3 = math.cos(la) * math.sin(lo)
                    z3 = math.cos(la) * math.cos(lo)
                    if z3 < 0.35:
                        continue
                    x = int(cx + x3 * scale - len(word) / 2)
                    y = int(cy - math.sin(la) * scale * 0.52)
                    if any(abs(y - py) < 2 and x < px + pw and px < x + len(word)
                           for px, py, pw in placed):
                        continue
                    placed.append((x, y, len(word)))
                    if 0 <= y < rows:
                        for i, ch in enumerate(word):
                            if 0 <= x + i < cols:
                                grid[y][x + i] = ch
                                colours[y][x + i] = (255, 200, 230)

            sentences = int(22000 * form)
            languages = int(28 * form)
            header = f"sentences: {sentences:,}    languages: {languages}"
            x0 = int(cx - len(header) / 2)
            for i, ch in enumerate(header):
                if 0 <= x0 + i < cols:
                    grid[1][x0 + i] = ch
                    colours[1][x0 + i] = (255, 220, 240)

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
