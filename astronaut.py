#!/usr/bin/env python3
"""Astronaut — Termux: a lone astronaut drifts toward a planet.
Run: python astronaut.py
"""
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

rng=random.Random(21)
stars=[(rng.random(),rng.random()) for _ in range(140)]
def draw(put,W,H,t):
    for sx,sy in stars: put(sx*W,sy*H,"·",(170,190,230))
    px,py=W*0.78,H*0.30
    for dy in range(-6,7):
        for dx in range(-12,13):
            if (dx/12)**2+(dy/6)**2<1:
                band=0.75+0.25*math.sin(dy*1.2)
                put(px+dx,py+dy,"●",(int(120*band),int(190*band),int(255*band)))
    for i in range(70):
        a=i/70*6.283
        put(px+math.cos(a)*16,py+math.sin(a)*5,"·",(220,200,160))
    ax=W*0.34+math.sin(t*0.5)*3; ay=H*0.52+math.sin(t*0.8)*3
    for dy in range(-3,4):
        for dx in range(-5,6):
            if (dx/5)**2+(dy/3)**2<1: put(ax+dx,ay-6+dy,"●",(240,244,250))
    put(ax,ay-6,"●",(70,120,190))
    for dy in range(7):
        for dx in range(-4,5): put(ax+dx,ay-2+dy,"█",(225,230,240))
    put(ax,ay+1,"●",(255,90,90))
    for j in range(8):
        put(ax-5-j*0.8,ay-1+j*0.7,"●",(225,230,240))
        put(ax+5+j*0.8,ay-2-j*0.4,"●",(225,230,240))
        put(ax-2-j*0.3,ay+5+j,"●",(225,230,240))
        put(ax+2+j*0.5,ay+5+j,"●",(225,230,240))
    for j in range(16):
        put(ax-6-j*1.4,ay-4+math.sin(j*0.7+t*2)*1.5,"·",(200,210,230))
if __name__=="__main__": run(draw)
