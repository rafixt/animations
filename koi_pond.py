#!/usr/bin/env python3
"""Koi Pond — Termux: koi fish swim in a rainy pond with a firefly.
Run: python koi_pond.py"""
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

rng=random.Random(6)
rain=[(rng.random(),rng.random()) for _ in range(80)]
kois=[(0.0,(255,130,60)),(2.1,(255,240,230)),(4.2,(255,90,90))]
def draw(put,W,H,t):
    for rx,ry in rain:
        y=((ry+t*0.25)%1)*H; put(rx*W,y,"|",(110,160,210))
    for off,col in kois:
        for j in range(16):
            u=j/15; a=t*0.5+off-u*0.9
            r=min(W,H*2)*(0.30-0.05*math.sin(off))
            x=W/2+math.cos(a)*r; y=H/2+math.sin(a)*r*0.45
            ch="●" if j<3 else ("◉" if j==0 else "·")
            put(x,y,"●" if j<8 else "·",col if j<8 else (200,160,140))
        # tail
        a=t*0.5+off-0.95; r=min(W,H*2)*0.30
        put(W/2+math.cos(a)*r,H/2+math.sin(a)*r*0.45,"≋",col)
    fx=W/2+math.sin(t*0.9)*W*0.32; fy=H*0.3+math.sin(t*1.7)*3
    glow=0.6+0.4*math.sin(t*5)
    put(fx,fy,"●",(int(255*glow),int(240*glow),int(140*glow)))
    for ring in range(2):
        rr=((t*0.35+ring*0.5)%1)*min(W,H*2)*0.4
        for i in range(60):
            a=i/60*6.283
            put(W/2+math.cos(a)*rr,H/2+math.sin(a)*rr*0.45,"·",(80,130,180))
if __name__=="__main__": run(draw)
