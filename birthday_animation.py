#!/usr/bin/env python3
"""
Birthday Animation - Termux edition.

A pink 3D fly-through of floating birthday messages: giant words
whizz past the camera, hearts and stars drift by, and the camera
swerves gently as it flies.

    python birthday_animation.py
    python birthday_animation.py --name "Priya"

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
PINKS = [(255, 126, 182), (255, 178, 214), (255, 255, 255),
         (255, 90, 160), (255, 205, 230)]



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
    ap = argparse.ArgumentParser(description="Birthday animation in Termux")
    ap.add_argument("--name", default="",
                    help='who it is for, e.g. --name "Priya"')
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--duration", type=float, default=0,
                    help="stop after this many seconds (0 = loop)")
    ap.add_argument("--frames", type=int, default=0,
                    help="show only this many frames (for testing)")
    args = ap.parse_args()

    messages = ["Happy birthday", "I love you", "You mean so much to me",
                "Forever", "Make a wish", "Stay happy always"]
    if args.name:
        messages[0] = f"Happy birthday {args.name}"

    term = shutil.get_terminal_size((80, 24))
    cols, rows = term.columns, term.lines
    rng = random.Random(7)

    # Floating items in a tunnel the camera flies through.
    items = []
    for i in range(130):
        items.append({
            "x": rng.uniform(-2.4, 2.4),
            "y": rng.uniform(-1.5, 1.5),
            "z": rng.uniform(1, 30),
            "kind": rng.choice(["heart", "star", "dot"]),
            "word": rng.choice(messages),
            "colour": rng.choice(PINKS),
        })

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
            cam_x = math.sin(t * 0.6) * 0.25
            cam_y = math.cos(t * 0.45) * 0.15
            cx, cy = cols / 2, rows / 2
            focal = cols * 0.55

            drawn = []
            for item in items:
                z = item["z"] - (t * 2.5) % 30
                if z < 0.6:
                    z += 30
                x = cx + (item["x"] - cam_x) * focal / z
                y = cy + (item["y"] - cam_y) * focal * 0.5 / z
                drawn.append((z, x, y, item))
            drawn.sort(key=lambda d: -d[0])

            for z, x, y, item in drawn:
                size = focal / z
                ch = {"heart": "♥", "star": "✦", "dot": "·"}[item["kind"]]
                if size > 30 and item["kind"] != "dot":
                    ch = "★" if item["kind"] == "star" else "♥"
                ix, iy = int(round(x)), int(round(y))
                if 0 <= ix < cols and 0 <= iy < rows:
                    grid[iy][ix] = ch
                    colours[iy][ix] = item["colour"]

            # One message at a time flies toward the camera, so the
            # words never overlap each other.
            msg_index = (int(t // 3.2) + 1) % len(messages)
            msg = messages[msg_index]
            prog = (t % 3.2) / 3.2
            lanes = [0.40, 0.52, 0.44, 0.58, 0.42, 0.54]
            msg_y = int(rows * lanes[msg_index % len(lanes)])
            text = " ".join(msg) if prog > 0.55 else msg
            if len(text) > cols - 2:
                text = msg
            bright = 0.35 + 0.65 * prog
            colour = tuple(int(c * bright) for c in (255, 150, 205))
            x0 = int(cx - len(text) / 2)
            if 0 <= msg_y < rows:
                for i, ch in enumerate(text):
                    if 0 <= x0 + i < cols:
                        grid[msg_y][x0 + i] = ch
                        colours[msg_y][x0 + i] = colour

            # Big greeting that pulses in the middle.
            greeting = messages[0]
            pulse = 0.75 + 0.25 * math.sin(t * 2.2)
            colour = tuple(int(c * pulse) for c in (255, 150, 200))
            x0 = int(cx - len(greeting) / 2)
            for i, ch in enumerate(greeting):
                if 0 <= x0 + i < cols:
                    grid[int(rows * 0.72)][x0 + i] = ch
                    colours[int(rows * 0.72)][x0 + i] = colour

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
