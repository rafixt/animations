#!/usr/bin/env python3
"""Vagabond — Termux: a lone swordsman under falling petals, drawn in dots.
Run: python vagabond.py"""
import argparse, math, random, shutil, sys, time

def sig(out):
    if not out.isatty(): return
    c,r=shutil.get_terminal_size((80,24))
    for i,l in enumerate(["╭──────────╮","│  RAFIxT  │","╰──────────╯"]):
        out.write(f"\033[{r-2+i};{max(1,c-12)}H{l}")
def run(draw):
    ap=argparse.ArgumentParser(); ap.add_argument("--frames",type=int,default=0); a=ap.parse_args()
    out=sys.stdout; f=0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols,rows=shutil.get_terminal_size((80,24)); W,H=max(30,cols-2),max(18,rows-2)
            g=[[" "]*W for _ in range(H)]; c=[[None]*W for _ in range(H)]
            def put(x,y,ch,col):
                xi,yi=int(round(x)),int(round(y))
                if 0<=xi<W and 0<=yi<H: g[yi][xi]=ch; c[yi][xi]=col
            draw(put,W,H,f/24)
            px,py=max(0,(cols-W)//2),max(0,(rows-H)//2)
            buf=["\033[H"+"\n"*py]
            for yi in range(H):
                line=[" "*px]; last=None
                for xi in range(W):
                    col=c[yi][xi]
                    if col!=last: line.append("\033[0m" if col is None else f"\033[38;2;{col[0]};{col[1]};{col[2]}m"); last=col
                    line.append(g[yi][xi])
                line.append("\033[0m\033[K"); buf.append("".join(line))
            out.write("\n".join(buf)+"\033[J"); sig(out); out.flush()
            f+=1
            if a.frames and f>=a.frames: break
            time.sleep(1/24)
    except KeyboardInterrupt: pass
    finally: out.write("\033[0m\033[?25h\033[?1049l"); out.flush()

rng=random.Random(13)
petals=[(rng.random(),rng.random()) for _ in range(70)]
ART=[
"        ▄▄▄▄        ",
"      ▄██████▄      ",
"     ██████████     ",
"    ████▀▀████    ",
"    ███    ███    ",
"     ▀██████▀     ",
"   ▄▄████████▄▄   ",
"  ██████████████  ",
" ██████    ██████ ",
"██████      ██████",
" █████  ██  █████ ",
"  ████  ██  ████  ",
"  ████  ██  ████  ",
"   ██   ██   ██   ",
"   ██   ██   ██   ",
"  ███   ██   ███  ",
]
def draw(put,W,H,t):
    # moon
    mx,my=W*0.78,H*0.18
    for dy in range(-4,5):
        for dx in range(-8,9):
            if (dx/8)**2+(dy/4)**2<1: put(mx+dx,my+dy,"●",(245,240,220))
    for px,py in petals:
        y=((py+t*0.045)%1)*H; x=((px+0.03*math.sin(t*2+py*9))%1)*W
        put(x,y,"●",(255,170,195))
    sway=int(round(math.sin(t*0.7)*1))
    x0=int(W/2-10)+sway; y0=int(H/2-8)
    for j,row in enumerate(ART):
        for i,ch in enumerate(row):
            if ch!=" ": put(x0+i,y0+j,ch,(225,228,235))
    # katana
    for j in range(12):
        put(x0+17+j,y0+9+j//2,"╲",(200,220,255))
    for x in range(W):
        if rng.random()<0.9: put(x,H-4+int(math.sin(x*0.4+t)*0.6),"·",(120,140,120))
if __name__=="__main__": run(draw)
