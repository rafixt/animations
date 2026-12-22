#!/usr/bin/env python3
"""ASCII Eye — Termux: a cinematic eye made of dots. The iris looks around,
the eyelid blinks, and petals drift past. Pure Python.
Run: python ascii_eye.py   (Ctrl+C to stop)"""
import argparse, math, random, shutil, sys, time

def draw_signature(out):
    if not out.isatty():
        return
    cols, rows = shutil.get_terminal_size((80, 24))
    box = ["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]
    for i, line in enumerate(box):
        out.write(f"\033[{rows-2+i};{max(1, cols-12)}H{line}")

def main():
    ap = argparse.ArgumentParser(description="ASCII Eye — Termux")
    ap.add_argument("--frames", type=int, default=0, help="stop after N frames (for testing)")
    args = ap.parse_args()
    rng = random.Random(7)
    petals = [[rng.random(), rng.random(), rng.uniform(.5, 1.3)] for _ in range(60)]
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
            ew, eh = W * 0.44, H * 0.20
            # blink: closes briefly every ~4 seconds
            ph = t % 4.0
            lid = 1.0
            if ph > 3.7:
                lid = abs(math.cos((ph - 3.7) / 0.3 * math.pi))
            gaze_x = math.sin(t * 0.55) * ew * 0.22
            gaze_y = math.sin(t * 0.83 + 1) * eh * 0.22
            def put(x, y, ch, c):
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < W and 0 <= yi < H:
                    grid[yi][xi] = ch; col[yi][xi] = c
            for yy in range(H):
                for xx in range(W):
                    nx, ny = (xx - cx) / ew, (yy - cy) / (eh * max(lid, 0.06))
                    d = nx * nx + ny * ny
                    if d < 1.0:
                        # sclera with soft shading
                        shade = 235 - int(70 * d)
                        put(xx, yy, "●", (shade, shade - 8, shade - 22))
                    elif d < 1.14:
                        put(xx, yy, "●", (52, 36, 30))  # eyelid line
            # iris + pupil
            ix, iy = cx + gaze_x, cy + gaze_y
            ir = eh * 0.78
            for yy in range(H):
                for xx in range(W):
                    d = math.hypot((xx - ix) / 2, yy - iy)
                    if d < ir * 0.42:
                        put(xx, yy, "●", (12, 10, 12))
                    elif d < ir:
                        ring = d / ir
                        c = (int(150 - 80 * ring), int(90 - 40 * ring), int(40 - 15 * ring))
                        put(xx, yy, "●", c)
                    elif d < ir * 1.12:
                        put(xx, yy, "●", (40, 26, 20))
            # highlight
            put(ix - ir * 0.7, iy - ir * 0.45, "●", (255, 255, 255))
            put(ix - ir * 0.55, iy - ir * 0.45, "●", (255, 255, 255))
            # lashes
            for k in range(17):
                a = math.pi + k / 16 * math.pi
                x = cx + math.cos(a) * ew
                y = cy + math.sin(a) * eh * max(lid, 0.06)
                for j in range(1, 4):
                    put(x + math.cos(a) * j * 1.4, y + math.sin(a) * j * 0.8, "·", (30, 22, 20))
            # drifting petals
            for p in petals:
                p[1] += 0.0016 * p[2]; p[0] += math.sin(t * 2 + p[1] * 9) * 0.0007
                if p[1] > 1.02:
                    p[1] = -0.02; p[0] = rng.random()
                put(p[0] * W, p[1] * H, "●", (255, 150, 185))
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
