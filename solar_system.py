#!/usr/bin/env python3
"""Solar System — Termux: eight planets orbit a glowing sun.
Run: python solar_system.py"""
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

PLANETS=[(0.14,(190,170,160),2.6),(0.20,(255,205,140),2.0),(0.27,(90,170,255),1.6),
(0.34,(255,120,80),1.3),(0.46,(255,200,150),0.8),(0.58,(240,220,170),0.6),
(0.70,(150,230,240),0.45),(0.82,(110,140,255),0.35)]
rng=random.Random(5)
stars=[(rng.random(),rng.random()) for _ in range(130)]
def draw(put,W,H,t):
    cx,cy=W/2,H/2; R=min(W/2-2,H)
    for sx,sy in stars: put(sx*W,sy*H,"·",(150,170,210))
    for rr,col,sp in PLANETS:
        for i in range(90):
            a=i/90*6.283
            put(cx+math.cos(a)*rr*R,cy+math.sin(a)*rr*R*0.5,"·",(70,90,130))
        a=t*sp+rr*20
        x,y=cx+math.cos(a)*rr*R,cy+math.sin(a)*rr*R*0.5
        put(x,y,"●",col)
        if rr>0.5:
            put(x-1,y,"●",col); put(x+1,y,"●",col)
    pulse=1+0.06*math.sin(t*3)
    for dy in range(-3,4):
        for dx in range(-6,7):
            if (dx/6)**2+(dy/3)**2<pulse: put(cx+dx,cy+dy,"●",(255,220,110))
    put(cx,cy,"●",(255,250,220))
if __name__=="__main__": run(draw)
