#!/usr/bin/env python3
"""Infinity Heart — Termux: a glowing heart drawn by an infinity loop of
light, with sparkles. Pure Python. Run: python infinity_heart.py"""
import argparse, math, random, shutil, sys, time

def draw_signature(out):
    if not out.isatty(): return
    cols, rows = shutil.get_terminal_size((80, 24))
    for i, line in enumerate(["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]):
        out.write(f"\033[{rows-2+i};{max(1, cols-12)}H{line}")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--frames",type=int,default=0); a=ap.parse_args()
    rng=random.Random(9)
    sparks=[[rng.random(),rng.random()] for _ in range(70)]
    out=sys.stdout; frame=0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols,rows=shutil.get_terminal_size((80,24)); W,H=max(30,cols-2),max(18,rows-2)
            grid=[[" "]*W for _ in range(H)]; col=[[None]*W for _ in range(H)]
            t=frame/30; cx,cy=W/2,H/2; S=min(W/34,H/17)*(1+0.05*math.sin(t*3))
            def put(x,y,ch,c):
                xi,yi=int(round(x)),int(round(y))
                if 0<=xi<W and 0<=yi<H: grid[yi][xi]=ch; col[yi][xi]=c
            for s in sparks:
                s[1]-=0.0012
                if s[1]<0: s[1]=1; s[0]=rng.random()
                put(s[0]*W,s[1]*H,"·",(255,190,215))
            # heart curve, drawn as a travelling light with a fading trail
            N=420; head=(t*0.45)%1.0
            for i in range(N):
                u=i/N; ang=u*2*math.pi
                x=16*math.sin(ang)**3
                y=13*math.cos(ang)-5*math.cos(2*ang)-2*math.cos(3*ang)-math.cos(4*ang)
                d=(head-u)%1.0
                glow=max(0.12,1-d*1.6)
                c=(int(255*glow),int(70*glow+30),int(130*glow+40))
                put(cx+x*S,cy-y*S*0.52,"●",c)
                if d<0.02: put(cx+x*S,cy-y*S*0.52,"●",(255,255,255))
            # infinity loop inside
            for i in range(160):
                u=i/160*2*math.pi
                x=7.5*math.sin(u); y=3.4*math.sin(u)*math.cos(u)
                put(cx+x*S,cy+1-y*S*0.52,"●",(255,215,120))
            pad_x=max(0,(cols-W)//2); pad_y=max(0,(rows-H)//2)
            buf=["\033[H"+"\n"*pad_y]
            for yi in range(H):
                line=[" "*pad_x]; last=None
                for xi in range(W):
                    c=col[yi][xi]
                    if c!=last: line.append("\033[0m" if c is None else f"\033[38;2;{c[0]};{c[1]};{c[2]}m"); last=c
                    line.append(grid[yi][xi])
                line.append("\033[0m\033[K"); buf.append("".join(line))
            out.write("\n".join(buf)+"\033[J"); draw_signature(out); out.flush()
            frame+=1
            if a.frames and frame>=a.frames: break
            time.sleep(1/30)
    except KeyboardInterrupt: pass
    finally: out.write("\033[0m\033[?25h\033[?1049l"); out.flush()
if __name__=="__main__": main()
