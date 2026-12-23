#!/usr/bin/env python3
"""Universe — Termux: a spinning galaxy of stars with planets orbiting.
Pure Python. Run: python universe.py  (Ctrl+C to stop)"""
import argparse, math, random, shutil, sys, time

def draw_signature(out):
    if not out.isatty(): return
    cols, rows = shutil.get_terminal_size((80, 24))
    for i, line in enumerate(["╭──────────╮", "│  RAFIxT  │", "╰──────────╯"]):
        out.write(f"\033[{rows-2+i};{max(1, cols-12)}H{line}")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--frames",type=int,default=0); a=ap.parse_args()
    rng=random.Random(3)
    stars=[]
    for _ in range(2600):
        arm=rng.randrange(2)*3.1416
        r=rng.random()**0.55
        stars.append((r, arm+r*3.4+rng.gauss(0,0.16), rng.choice([(255,255,255),(190,220,255),(255,230,190),(255,190,215),(170,240,255)])))
    planets=[(0.35,(90,200,255),"●"),(0.55,(255,170,90),"●"),(0.78,(190,140,255),"●")]
    out=sys.stdout; frame=0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols,rows=shutil.get_terminal_size((80,24)); W,H=max(30,cols-2),max(18,rows-2)
            grid=[[" "]*W for _ in range(H)]; col=[[None]*W for _ in range(H)]
            t=frame/24; cx,cy=W/2,H/2; R=min(W/1.9,H*1.05)
            def put(x,y,ch,c):
                xi,yi=int(round(x)),int(round(y))
                if 0<=xi<W and 0<=yi<H: grid[yi][xi]=ch; col[yi][xi]=c
            for r,ang,c in stars:
                spin=t*(0.9-r*0.65); rr=r*R
                x=cx+math.cos(ang+spin+r*3.2)*rr*1.9; y=cy+math.sin(ang+spin+r*3.2)*rr*0.62
                tw=0.8+0.2*math.sin(t*3+ang*7)
                put(x,y,"●",tuple(int(v*tw) for v in c))
            for rr,c,ch in planets:
                ang=t*(1.1-rr)+rr*9
                put(cx+math.cos(ang)*rr*R*1.9,cy+math.sin(ang)*rr*R*0.62,ch,c)
            put(cx,cy,"●",(255,245,200)); put(cx-1,cy,"●",(255,225,150)); put(cx+1,cy,"●",(255,225,150))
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
            time.sleep(1/24)
    except KeyboardInterrupt: pass
    finally: out.write("\033[0m\033[?25h\033[?1049l"); out.flush()
if __name__=="__main__": main()
