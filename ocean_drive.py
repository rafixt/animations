#!/usr/bin/env python3
"""Ocean Drive — Termux: retro sunset drive with palms and neon.
Run: python ocean_drive.py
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
    cx,cy=W/2,H*0.40
    for dy in range(-7,8):
        for dx in range(-13,14):
            if (dx/13)**2+(dy/7)**2<1 and dy<3:
                put(cx+dx,cy+dy,"●",(255,int(170-abs(dy)*9),90))
    for x in range(W): put(x,cy+4,"─",(255,120,170))
    # road
    for j in range(int(H*0.42)):
        u=j/(H*0.42); half=2+u*W*0.42; y=cy+5+j
        put(cx-half,y,"╱",(255,90,200)); put(cx+half,y,"╲",(90,220,255))
        if int(j+t*14)%6<3: put(cx,y,"│",(255,240,180))
    # palms
    for side in (-1,1):
        bx=cx+side*W*0.40; by=cy+5
        for j in range(12): put(bx+side*j*0.25,by-j,"│",(90,200,140))
        for k in range(6):
            a=-2.6+k*0.55
            for j in range(8):
                put(bx+side*3+math.cos(a)*j*1.2,by-12+math.sin(a)*j*0.7+j*0.22,"·",(110,235,160))
    # car
    carx=cx+math.sin(t*1.2)*4; cary=H*0.86
    for dx in range(-11,12): put(carx+dx,cary,"█",(40,44,70))
    for dx in range(-7,8): put(carx+dx,cary-2,"█",(55,62,95))
    put(carx-9,cary+1,"●",(255,240,180)); put(carx+9,cary+1,"●",(255,240,180))
    put(carx-7,cary+2,"●",(20,20,28)); put(carx+7,cary+2,"●",(20,20,28))
if __name__=="__main__": run(draw)
