#!/usr/bin/env python3
"""Lyrics — Termux: karaoke-style song lines typed in the middle of the
screen with floating notes. Pure Python. Run: python lyrics.py"""
import argparse, math, random, shutil, sys, time

def draw_signature(out):
    if not out.isatty(): return
    cols, rows = shutil.get_terminal_size((80, 24))
    for i, line in enumerate(["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]):
        out.write(f"\033[{rows-2+i};{max(1, cols-12)}H{line}")

LINES=[
 ("Under the moonlight, soft and slow", (255,190,220)),
 ("your name is the song my heart knows", (255,170,200)),
 ("every star above is listening too", (170,210,255)),
 ("the whole wide sky is singing with you", (150,230,255)),
 ("hold my hand and never let go", (255,215,150)),
 ("love is a river, watch it flow", (170,255,200)),
 ("through every night and every day", (255,190,220)),
 ("in my heart you will always stay", (255,150,190)),
]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--frames",type=int,default=0); a=ap.parse_args()
    rng=random.Random(5)
    notes=[[rng.random(),rng.random(),rng.choice(["♪","♫","♬"])] for _ in range(26)]
    out=sys.stdout; frame=0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols,rows=shutil.get_terminal_size((80,24)); t=frame/30
            cycle=4.2; idx=int(t//cycle)%len(LINES); ph=(t%cycle)/cycle
            text,color=LINES[idx]
            shown=text[:int(len(text)*min(1,ph*1.7))]
            buf=["\033[H"]
            for y in range(rows-1):
                line=[" "]*cols; cols_c=[None]*cols
                for nx,ny,ch in notes:
                    yy=int(((ny-t*0.03)%1.0)*(rows-1)); xx=int((nx+0.02*math.sin(t+ny*9))%1.0*(cols-1))
                    if yy==y: line[xx]=ch; cols_c[xx]=(140,190,255)
                if y==rows//2-1:
                    start=max(0,(cols-len(text))//2)
                    for i,ch in enumerate(shown):
                        if start+i<cols: line[start+i]=ch; cols_c[start+i]=color
                if y==rows//2+1:
                    dots="●"*int(ph*20); start=max(0,(cols-20)//2)
                    for i,ch in enumerate(dots):
                        if start+i<cols: line[start+i]=ch; cols_c[start+i]=(255,120,170)
                s=[]; last=None
                for xi in range(cols):
                    c=cols_c[xi]
                    if c!=last: s.append("\033[0m" if c is None else f"\033[38;2;{c[0]};{c[1]};{c[2]}m"); last=c
                    s.append(line[xi])
                buf.append("".join(s)+"\033[0m\033[K")
            out.write("\n".join(buf)+"\033[J"); draw_signature(out); out.flush()
            frame+=1
            if a.frames and frame>=a.frames: break
            time.sleep(1/30)
    except KeyboardInterrupt: pass
    finally: out.write("\033[0m\033[?25h\033[?1049l"); out.flush()
if __name__=="__main__": main()
