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

LINES=['You make ordinary days feel special', 'You make quiet moments feel like home', 'You make hard times shine brighter', 'You make small things feel easier', 'You make grey mornings become memories', 'You make long nights feel magical', 'You make simple places feel safe', 'You make tough weeks feel warm', 'You make empty rooms become beautiful', 'You make slow Sundays feel alive', 'Your smile makes ordinary days feel special', 'Your smile makes quiet moments feel like home', 'Your smile makes hard times shine brighter', 'Your smile makes small things feel easier', 'Your smile makes grey mornings become memories', 'Your smile makes long nights feel magical', 'Your smile makes simple places feel safe', 'Your smile makes tough weeks feel warm', 'Your smile makes empty rooms become beautiful', 'Your smile makes slow Sundays feel alive', 'Your laugh makes ordinary days feel special', 'Your laugh makes quiet moments feel like home', 'Your laugh makes hard times shine brighter', 'Your laugh makes small things feel easier', 'Your laugh makes grey mornings become memories', 'Your laugh makes long nights feel magical', 'Your laugh makes simple places feel safe', 'Your laugh makes tough weeks feel warm', 'Your laugh makes empty rooms become beautiful', 'Your laugh makes slow Sundays feel alive', 'Your voice makes ordinary days feel special', 'Your voice makes quiet moments feel like home', 'Your voice makes hard times shine brighter', 'Your voice makes small things feel easier', 'Your voice makes grey mornings become memories', 'Your voice makes long nights feel magical', 'Your voice makes simple places feel safe', 'Your voice makes tough weeks feel warm', 'Your voice makes empty rooms become beautiful', 'Your voice makes slow Sundays feel alive', 'Your presence makes ordinary days feel special', 'Your presence makes quiet moments feel like home', 'Your presence makes hard times shine brighter', 'Your presence makes small things feel easier', 'Your presence makes grey mornings become memories', 'Your presence makes long nights feel magical', 'Your presence makes simple places feel safe', 'Your presence makes tough weeks feel warm', 'Your presence makes empty rooms become beautiful', 'Your presence makes slow Sundays feel alive', 'You turn ordinary days feel special', 'You turn quiet moments feel like home', 'You turn hard times shine brighter', 'You turn small things feel easier', 'You turn grey mornings become memories', 'You turn long nights feel magical', 'You turn simple places feel safe', 'You turn tough weeks feel warm', 'You turn empty rooms become beautiful', 'You turn slow Sundays feel alive', 'Your kindness turns ordinary days feel special', 'Your kindness turns quiet moments feel like home', 'Your kindness turns hard times shine brighter', 'Your kindness turns small things feel easier', 'Your kindness turns grey mornings become memories', 'Your kindness turns long nights feel magical', 'Your kindness turns simple places feel safe', 'Your kindness turns tough weeks feel warm', 'Your kindness turns empty rooms become beautiful', 'Your kindness turns slow Sundays feel alive', 'Your courage turns ordinary days feel special', 'Your courage turns quiet moments feel like home', 'Your courage turns hard times shine brighter', 'Your courage turns small things feel easier', 'Your courage turns grey mornings become memories', 'Your courage turns long nights feel magical', 'Your courage turns simple places feel safe', 'Your courage turns tough weeks feel warm', 'Your courage turns empty rooms become beautiful', 'Your courage turns slow Sundays feel alive', 'Your warmth turns ordinary days feel special', 'Your warmth turns quiet moments feel like home', 'Your warmth turns hard times shine brighter', 'Your warmth turns small things feel easier', 'Your warmth turns grey mornings become memories', 'Your warmth turns long nights feel magical', 'Your warmth turns simple places feel safe', 'Your warmth turns tough weeks feel warm', 'Your warmth turns empty rooms become beautiful', 'Your warmth turns slow Sundays feel alive', 'Your light turns ordinary days feel special', 'Your light turns quiet moments feel like home', 'Your light turns hard times shine brighter', 'Your light turns small things feel easier', 'Your light turns grey mornings become memories', 'Your light turns long nights feel magical', 'Your light turns simple places feel safe', 'Your light turns tough weeks feel warm', 'Your light turns empty rooms become beautiful', 'Your light turns slow Sundays feel alive']
rng=random.Random(3)
stars=[(rng.random(),rng.random()) for _ in range(110)]
def draw(put,W,H,t):
    for sx,sy in stars:
        tw=0.5+0.5*math.sin(t*2+sx*40)
        put(sx*W,sy*H,"·",(int(255*tw),int(225*tw),int(160*tw)))
    step=1.1
    idx=int(t//step)%len(LINES); ph=(t%step)/step
    # stacked lines above (previous ones, newest at bottom of stack)
    stack_top=2; max_rows=max(4,H-14)
    shown=[]
    for k in range(idx):
        shown.append((k,LINES[k]))
    shown=shown[-max_rows:]
    for j,(k,line) in enumerate(shown):
        age=len(shown)-j
        bright=max(90,235-age*14)
        text=f"{k+1}. {line}"
        if len(text)>W-4: text=text[:W-4]
        for i,ch in enumerate(text):
            put(2+i,stack_top+j*1,ch,(bright,int(bright*0.88),int(bright*0.62)))
    # current line appears fast in the middle
    text=LINES[idx]
    fade=min(1,ph*6)
    words=text.split(); lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)+1>W-8: lines.append(cur); cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur)
    cy=H-9
    for j,line in enumerate(lines):
        for i,ch in enumerate(line):
            put(int(W/2-len(line)/2)+i,cy+j*2,ch,(int(255*fade),int(228*fade),int(175*fade)))
    num=f"{idx+1} / 100"
    for i,ch in enumerate(num): put(int(W/2-len(num)/2)+i,H-3,ch,(210,190,150))
if __name__=="__main__": run(draw)
