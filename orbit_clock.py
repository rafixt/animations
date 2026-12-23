#!/usr/bin/env python3
"""Orbit Clock — Termux: planets orbit the sun to show the real time.
Run: python orbit_clock.py"""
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

import datetime
rng=random.Random(15)
stars=[(rng.random(),rng.random()) for _ in range(110)]
def draw(put,W,H,t):
    now=datetime.datetime.now()
    cx,cy=W/2,H/2; R=min(W/2-2,H)
    for sx,sy in stars: put(sx*W,sy*H,"·",(150,170,210))
    hands=[(0.40,now.hour%12/12,(255,170,90)),(0.66,(now.minute+now.second/60)/60,(120,220,255)),
           (0.88,(now.second+now.microsecond/1e6)/60,(255,120,170))]
    for rr,frac,col in hands:
        for i in range(100):
            a=i/100*6.283
            put(cx+math.cos(a)*rr*R,cy+math.sin(a)*rr*R*0.5,"·",(95,120,165))
        a=frac*6.283-1.5708
        x,y=cx+math.cos(a)*rr*R,cy+math.sin(a)*rr*R*0.5
        for dy in range(-1,2):
            for dx in range(-2,3):
                if (dx/2)**2+dy*dy<1.4: put(x+dx,y+dy,"●",col)
    for dy in range(-2,3):
        for dx in range(-4,5):
            if (dx/4)**2+(dy/2)**2<1: put(cx+dx,cy+dy,"●",(255,225,130))
    for label,fx,fy in [("12",0,-1),("3",1,0),("6",0,1),("9",-1,0)]:
        for i,ch in enumerate(label):
            put(int(cx+fx*R*0.98-len(label)/2)+i,cy+fy*R*0.52,ch,(200,212,235))
    txt=now.strftime("%H:%M:%S")
    for i,ch in enumerate(txt): put(int(cx-len(txt)/2)+i,H*0.90,ch,(230,235,245))
if __name__=="__main__": run(draw)
