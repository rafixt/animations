#!/usr/bin/env python3
"""Suspended — Termux: a glowing frame floats and slowly reveals a heart.
Run: python suspended.py"""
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

rng=random.Random(9)
motes=[(rng.random(),rng.random()) for _ in range(80)]
HEART=[]
for i in range(900):
    a=rng.uniform(0,6.283); r=rng.random()**0.5
    HEART.append((16*math.sin(a)**3*r,(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))*r))
def draw(put,W,H,t):
    for mx,my in motes: put(mx*W,((my-t*0.02)%1)*H,"·",(190,205,240))
    cx,cy=W/2,H/2+math.sin(t*0.9)*2; fw,fh=int(W*0.62),int(H*0.52)
    x0,y0=int(cx-fw/2),int(cy-fh/2)
    for x in range(fw):
        put(x0+x,y0,"─",(230,220,200)); put(x0+x,y0+fh,"─",(230,220,200))
    for y in range(fh):
        put(x0,y0+y,"│",(230,220,200)); put(x0+fw,y0+y,"│",(230,220,200))
    for cxr,cyr in [(x0,y0),(x0+fw,y0),(x0,y0+fh),(x0+fw,y0+fh)]: put(cxr,cyr,"●",(255,215,140))
    reveal=min(1,(t%8)/4)
    S=min(fw/34,fh/15)
    for x,y in HEART:
        if (y+17)/34<reveal:
            put(cx+x*S,cy-y*S*0.55,"●",(255,130,175))
    for j in range(6): put(cx,y0-1-j,"│",(160,170,200))
if __name__=="__main__": run(draw)
