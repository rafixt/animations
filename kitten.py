#!/usr/bin/env python3
"""Kitten — Termux: a kitten plays with a ball of yarn.
Run: python kitten.py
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

def draw(put,W,H,t):
    cx,cy=W/2,H*0.52; bob=math.sin(t*2.4)*1.2
    # ears
    for side in (-1,1):
        for j in range(5):
            put(cx+side*(7-j),cy-9+j+bob,"▲",(245,190,150))
    for dy in range(-6,7):
        for dx in range(-11,12):
            if (dx/11)**2+(dy/6)**2<1: put(cx+dx,cy+dy+bob,"●",(250,205,165))
    blink=0.15 if (t%3.4)>3.2 else 1
    put(cx-4,cy-1+bob,"●",(40,35,45)); put(cx+4,cy-1+bob,"●",(40,35,45))
    put(cx,cy+2+bob,"●",(240,120,150))
    for side in (-1,1):
        for j in range(7):
            put(cx+side*(6+j),cy+1+bob+j*0.25,"─",(240,240,240))
            put(cx+side*(6+j),cy+3+bob-j*0.15,"─",(240,240,240))
    # yarn ball rolling
    bx=cx+math.sin(t*1.6)*W*0.30; by=H*0.80
    for dy in range(-3,4):
        for dx in range(-5,6):
            if (dx/5)**2+(dy/3)**2<1: put(bx+dx,by+dy,"●",(240,90,140))
    for j in range(18):
        put(bx-j*1.1,by+3+math.sin(j*0.8+t*3)*1.2,"·",(240,90,140))
    paw=math.sin(t*3.2)*2
    put(cx+9,cy+8+paw,"●",(250,205,165))
if __name__=="__main__": run(draw)
