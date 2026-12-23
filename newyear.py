#!/usr/bin/env python3
"""New Year — Termux: snowy night, Christmas tree and fireworks.
Run: python newyear.py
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

rng=random.Random(28)
snow=[(rng.random(),rng.random()) for _ in range(110)]
def draw(put,W,H,t):
    for sx,sy in snow: put(sx*W,((sy+t*0.05)%1)*H,"·",(235,242,255))
    cx,base=W/2,H*0.82
    for layer in range(4):
        w=int(W*(0.16+layer*0.10)); y=int(H*(0.30+layer*0.13))
        for dy in range(int(H*0.13)):
            half=int(w*(dy/(H*0.13))*0.5)+2
            for dx in range(-half,half+1):
                put(cx+dx,y+dy,"▲" if dx%5==0 else "●",(60,175,105))
    put(cx,H*0.24,"★",(255,220,90))
    cols=[(255,90,90),(255,220,90),(120,220,255),(255,150,220)]
    for i in range(26):
        a=i*2.4; put(cx+math.sin(a)*W*0.16,H*(0.34+i*0.018),"●",cols[i%4])
    for j in range(4):
        for dx in range(-2,3): put(cx+dx,base+j,"█",(140,95,60))
    for f in range(3):
        ph=(t*0.5+f*0.37)%1; fx=W*(0.2+0.3*f); fy=H*0.20
        for i in range(26):
            a=i/26*6.283; r=ph*13
            put(fx+math.cos(a)*r,fy+math.sin(a)*r*0.55,"●",cols[(i+f)%4])
    txt="HAPPY NEW YEAR"
    for i,ch in enumerate(txt): put(int(cx-len(txt)/2)+i,H*0.92,ch,(255,225,150))
if __name__=="__main__": run(draw)
