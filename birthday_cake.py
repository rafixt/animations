#!/usr/bin/env python3
"""Birthday Cake — Termux: a glowing cake with nine flickering candles.
Run: python birthday_cake.py"""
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

rng=random.Random(2)
conf=[(rng.random(),rng.random(),rng.choice([(255,120,160),(120,220,255),(255,220,120),(170,255,190)])) for _ in range(70)]
def draw(put,W,H,t):
    cx=W/2; base=H*0.78; S=min(W,H*2)
    for px,py,col in conf: put(px*W,((py+t*0.04)%1)*H,"●",col)
    tiers=[(0.72,0.16,(255,150,190)),(0.56,0.15,(255,190,215)),(0.40,0.14,(255,225,235))]
    y=base
    for w,h,col in tiers:
        th=int(H*h); tw=int(W*w)
        for dy in range(th):
            for dx in range(-tw//2,tw//2):
                shade=1-abs(dx)/(tw/2)*0.25
                put(cx+dx,y-dy,"█",tuple(int(v*shade) for v in col))
        for dx in range(-tw//2,tw//2,3):
            put(cx+dx,y-th+1,"●",(255,255,255))
        y-=th
    for i in range(9):
        x=cx+(i-4)*W*0.045
        for dy in range(4): put(x,y-dy,"│",(255,240,200))
        fl=1+0.25*math.sin(t*11+i*1.7)
        put(x,y-4,"●",(255,int(190*fl),60)); put(x,y-5,"●",(255,int(230*fl),140))
    msg="HAPPY BIRTHDAY"
    for i,ch in enumerate(msg): put(int(cx-len(msg)/2)+i,base+3,ch,(255,215,120))
if __name__=="__main__": run(draw)
