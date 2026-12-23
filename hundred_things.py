#!/usr/bin/env python3
"""100 Things — Termux: kind statements appear one by one in gold light.
Run: python hundred_things.py"""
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

LINES=["You make ordinary days feel special","Your smile fixes bad days","You are stronger than you know",
"Your laugh is my favourite sound","You turn small moments into memories","The world is kinder with you in it",
"You are the calm in my storm","Every story is better with you","You shine without even trying",
"Being near you feels like home"]
rng=random.Random(3)
stars=[(rng.random(),rng.random()) for _ in range(110)]
def draw(put,W,H,t):
    for sx,sy in stars:
        tw=0.5+0.5*math.sin(t*2+sx*40)
        put(sx*W,sy*H,"·",(int(255*tw),int(225*tw),int(160*tw)))
    idx=int(t//3.6)%len(LINES); ph=(t%3.6)/3.6
    fade=min(1,ph*4,(1-ph)*4)
    text=LINES[idx]; words=text.split()
    lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)+1>W-8: lines.append(cur); cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur)
    for j,line in enumerate(lines):
        for i,ch in enumerate(line):
            put(int(W/2-len(line)/2)+i,H/2-len(lines)/2+j*2,ch,(int(255*fade),int(225*fade),int(170*fade)))
    num=f"{idx+1} / 100"
    for i,ch in enumerate(num): put(int(W/2-len(num)/2)+i,H*0.78,ch,(200,180,140))
if __name__=="__main__": run(draw)
