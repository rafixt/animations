#!/usr/bin/env python3
"""Black Hole — Termux: a spinning accretion disk of glowing dots around a
dark centre, with a bright photon ring and stars. Pure Python.
Run: python black_hole.py   (Ctrl+C to stop)"""
import argparse, math, random, shutil, sys, time

def draw_signature(out):
    if not out.isatty():
        return
    cols, rows = shutil.get_terminal_size((80, 24))
    box = ["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]
    for i, line in enumerate(box):
        out.write(f"\033[{rows-2+i};{max(1, cols-12)}H{line}")

def main():
    ap = argparse.ArgumentParser(description="Black Hole — Termux")
    ap.add_argument("--frames", type=int, default=0, help="stop after N frames (for testing)")
    args = ap.parse_args()
    rng = random.Random(42)
    particles = []
    for _ in range(2600):
        r = 1.12 + (rng.random() ** 2.0) * 1.9
        particles.append([r, rng.uniform(0, math.tau), rng.uniform(0.7, 1.3)])
    stars = [(rng.random(), rng.random(), rng.uniform(0, math.tau)) for _ in range(90)]
    out = sys.stdout
    frame = 0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols, rows = shutil.get_terminal_size((80, 24))
            W, H = max(30, cols - 2), max(18, rows - 2)
            grid = [[" "] * W for _ in range(H)]
            col = [[None] * W for _ in range(H)]
            t = frame / 24.0
            cx, cy = W / 2, H / 2
            R = min(W / 2, H) * 0.30
            def put(x, y, ch, c):
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < W and 0 <= yi < H:
                    grid[yi][xi] = ch; col[yi][xi] = c
            for sx, sy, ph in stars:
                if math.sin(t * 1.5 + ph) > -0.2:
                    put(sx * W, sy * H, "·", (170, 185, 220))
            # accretion disk: particles orbit, faster near the centre
            for r, ang, spd in particles:
                a = ang + t * spd * 1.9 / (r ** 1.5)
                x = cx + math.cos(a) * r * R
                y = cy + math.sin(a) * r * R * 0.30
                heat = max(0.0, 1.0 - (r - 1.12) / 1.9)
                bright = 0.75 + 0.45 * math.sin(a)  # doppler side brighter
                base = (255, int(120 + 110 * heat), int(40 + 160 * heat * heat))
                c = tuple(min(255, int(v * bright)) for v in base)
                put(x, y, "●" if heat > 0.25 else "·", c)
            # photon ring + dark centre (drawn last, on top)
            for yy in range(H):
                for xx in range(W):
                    d = math.hypot((xx - cx) / 2, yy - cy)
                    if d < R * 0.44:
                        grid[yy][xx] = " "; col[yy][xx] = None
                    elif d < R * 0.50:
                        put(xx, yy, "●", (255, 225, 170))
                    elif d < R * 0.58 and yy < cy:
                        put(xx, yy, "·", (255, 170, 90))
            for k in range(140):
                a = k / 140 * math.tau
                put(cx + math.cos(a) * R * 0.94, cy + math.sin(a) * R * 0.47, "●", (255, 232, 190))
            pad_x = max(0, (cols - W) // 2); pad_y = max(0, (rows - H) // 2)
            buf = ["\033[H" + "\n" * pad_y]
            for yi in range(H):
                line = [" " * pad_x]; last = None
                for xi in range(W):
                    c = col[yi][xi]
                    if c != last:
                        line.append("\033[0m" if c is None else f"\033[38;2;{c[0]};{c[1]};{c[2]}m")
                        last = c
                    line.append(grid[yi][xi])
                line.append("\033[0m\033[K")
                buf.append("".join(line))
            out.write("\n".join(buf) + "\033[J")
            draw_signature(out)
            out.flush()
            frame += 1
            if args.frames and frame >= args.frames:
                break
            time.sleep(1 / 24)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\033[0m\033[?25h\033[?1049l"); out.flush()

if __name__ == "__main__":
    main()
