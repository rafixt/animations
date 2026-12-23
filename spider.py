#!/usr/bin/env python3
"""Spider — Termux: a spider swings on its thread under the moon.
Run: python spider.py"""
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

rng=random.Random(12)
stars=[(rng.random(),rng.random()) for _ in range(90)]
def draw(put,W,H,t):
    for sx,sy in stars: put(sx*W,sy*H,"·",(160,180,220))
    mx,my=W*0.82,H*0.14
    for dy in range(-3,4):
        for dx in range(-6,7):
            if (dx/6)**2+(dy/3)**2<1: put(mx+dx,my+dy,"●",(245,240,220))
    swing=math.sin(t*0.9)*W*0.20
    sx,sy=W/2+swing,H*0.46+abs(math.sin(t*0.9))*3
    for j in range(int(sy)):
        u=j/max(1,sy); put(W/2+swing*u,j,"│",(200,210,230))
    # legs
    for side in (-1,1):
        for leg in range(4):
            for j in range(9):
                u=j/8
                x=sx+side*(2+u*9); y=sy-2+leg*1.6-math.sin(u*3.14)*3+u*3
                put(x,y,"·",(220,225,240))
    for dy in range(-2,3):
        for dx in range(-4,5):
            if (dx/4)**2+(dy/2)**2<1: put(sx+dx,sy+dy,"●",(45,42,60))
    put(sx,sy-3,"●",(45,42,60)); put(sx-1,sy-3,"●",(255,80,80)); put(sx+1,sy-3,"●",(255,80,80))
if __name__=="__main__": run(draw)
