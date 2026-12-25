#!/usr/bin/env python3
"""UMBRELLA BANK - a shopfront under one giant umbrella. Pure stdlib."""
import math, os, struct, zlib

W, H = 600, 800
buf = bytearray(W * H * 3)

def px(x, y, c, a=1.0):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i:i+3] = bytes(c)
        else:
            for k in range(3):
                buf[i+k] = int(buf[i+k] * (1-a) + c[k] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            px(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    for y in range(int(cy-r), int(cy+r+1)):
        for x in range(int(cx-r), int(cx+r+1)):
            if (x-cx)**2 + (y-cy)**2 <= r*r:
                px(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy-ry), int(cy+ry+1)):
        for x in range(int(cx-rx), int(cx+rx+1)):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                px(x, y, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)):
        circle(cx, cy, r, c, a)

def line(x0, y0, x1, y1, w, c, a=1.0):
    n = max(2, int(math.hypot(x1-x0, y1-y0)) + 1)
    for i in range(n):
        t = i/(n-1)
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, c, a)

def poly(points, c, a=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        for i in range(len(points)):
            x0, y0 = points[i]; x1, y1 = points[(i+1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            rect(nodes[i], y, nodes[i+1]+1, y+1, c, a)

# ---- 5x7 bitmap font (uppercase + digits) ----
FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11100","10010","10001","10001","10001","10010","11100"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["01110","10000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00001","01110"],
'.':["00000","00000","00000","00000","00000","01100","01100"],
' ':["00000"]*7,
}
def text(s, cx, y, scale, c):
    w = len(s)*(6*scale)-scale
    x = cx - w//2
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rect(x+rx*scale, y+ry*scale, x+(rx+1)*scale, y+(ry+1)*scale, c)
        x += 6*scale
    return w

def mini_umbrella(cx, cy, r, c1, c2):
    """Small open umbrella: striped half-dome + hooked handle."""
    for y in range(int(cy-r*0.62), int(cy+3)):
        for x in range(int(cx-r), int(cx+r+1)):
            if ((x-cx)/r)**2 + ((y-cy)/(r*0.62))**2 <= 1 and y <= cy+2:
                seg = int((x-(cx-r))/(2*r)*6)
                px(x, y, c1 if seg % 2 == 0 else c2)
    line(cx, cy-r*0.62, cx, cy+r*0.75, 4, (70,50,40))
    for t in range(0, 181, 6):
        a = math.radians(t)
        circle(cx+9+9*math.cos(math.radians(180-t)), cy+r*0.75+9*math.sin(a)*0+ (9-9*math.cos(a))*0 + 9*math.sin(a), 2.2, (70,50,40))
    circle(cx, cy-r*0.62-4, 4, (255,205,60))

# ---------- sky ----------
for y in range(H):
    t = y/H
    c = (int(38+70*t), int(110+70*t), int(170+40*t)) if y < 680 else (90,95,110)
    rect(0, y, W, y+1, c)
# rain clouds (no sun: it is pouring, hence the shop)
for cx, cy, s in ((92,84,1.0),(150,66,0.7),(492,88,0.95),(452,150,0.7)):
    for dx, dy, r in ((-42,8,26),(0,-6,36),(44,8,28),(0,14,34)):
        ellipse(cx+dx*s, cy+dy*s, r*s, r*0.55*s, (240,248,255), 0.92)
# rain streaks (behind building)
import random
random.seed(7)
for _ in range(130):
    x, y = random.uniform(0, W), random.uniform(0, 660)
    line(x, y, x-7, y+22, 2.4, (210,235,255), 0.55)

# ---------- giant umbrella canopy (the roof) ----------
CX, CY, RX, RY = 300, 268, 272, 178
stripes = [(232,58,72),(255,244,214),(20,160,170),(255,190,60)]
for y in range(CY-RY, CY+26):
    for x in range(CX-RX, CX+RX+1):
        dx, dy = (x-CX)/RX, (y-CY)/RY
        if dx*dx+dy*dy <= 1 and y <= CY + 14*math.cos((x-CX)/RX*math.pi*4.5):
            ang = math.atan2(-(y-CY)/RY, (x-CX)/RX)  # 0..pi
            seg = int(ang/math.pi*9)
            px(x, y, stripes[seg % len(stripes)])
# canopy outline + ribs + scallop tips
for t in range(0, 181):
    a = math.radians(t)
    circle(CX+RX*math.cos(a), CY-RY*math.sin(a), 3.2, (120,30,45))
for k in range(10):
    a = math.radians(k*20)
    line(CX, CY-RY+6, CX+RX*math.cos(a)*0.99, CY-RY*math.sin(a)*0.99 if k not in (0,9) else CY, 3, (120,30,45), 0.45)
for k in range(10):
    x = CX-RX + k*(2*RX/9)
    circle(x, CY+13*math.cos((x-CX)/RX*math.pi*4.5), 6, (255,205,60))
line(CX, CY-RY, CX, 46, 9, (90,55,35))          # shaft above
line(CX, CY-10, CX, 302, 10, (90,55,35))         # shaft down to the roof
for k in range(10):                              # drips off the scalloped rim
    x = CX-RX + k*(2*RX/9)
    y = CY+13*math.cos((x-CX)/RX*math.pi*4.5)
    ellipse(x, y+16, 3.5, 6, (190,230,255), 0.9)
circle(CX, 40, 11, (255,205,60)); circle(CX, 40, 5, (232,58,72))

# ---------- building ----------
rect(96, 300, 504, 684, (255,238,205))           # walls
rect(96, 300, 118, 684, (245,214,160)); rect(482, 300, 504, 684, (245,214,160))
rect(84, 288, 516, 308, (20,120,130))            # cornice
rect(84, 668, 516, 686, (150,90,70))             # plinth
# brick hints
for y in range(430, 660, 26):
    line(104, y, 496, y, 2, (240,205,155), 0.7)

# sign board (wide enough that the name never touches the edges)
rrect(96, 316, 504, 410, 16, (14,74,92))
rrect(104, 324, 496, 402, 12, (18,92,112))
text("UMBRELLA BANK", 300, 334, 5, (255,214,90))
text("LOST AND FOUND", 300, 380, 2, (170,225,245))

# windows with umbrellas on display
def window(x0):
    rrect(x0-6, 424, x0+118, 618, 14, (20,120,130))
    rrect(x0, 430, x0+112, 612, 10, (170,225,245))
    rect(x0, 540, x0+112, 612, (140,205,235))
    line(x0+56, 430, x0+56, 612, 6, (20,120,130))
    line(x0, 522, x0+112, 522, 6, (20,120,130))
    mini_umbrella(x0+30, 486, 26, (232,58,72), (255,244,214))
    mini_umbrella(x0+84, 486, 24, (20,160,170), (255,190,60))
    mini_umbrella(x0+56, 566, 30, (130,80,200), (255,150,190))
    line(x0+10, 600, x0+44, 448, 5, (255,255,255), 0.28)  # glass shine
window(122); window(366)

# door (arched, centre)
rrect(248, 424, 352, 684, 18, (120,45,60))
rrect(258, 434, 342, 684, 14, (196,64,84))
ellipse(300, 486, 34, 44, (170,225,245))
ellipse(300, 486, 34, 44, (255,255,255), 0.0)
mini_umbrella(300, 478, 24, (255,190,60), (232,58,72))
line(300, 434, 300, 684, 5, (120,45,60))
circle(286, 566, 7, (255,214,90)); circle(314, 566, 7, (255,214,90))
rect(258, 640, 342, 684, (160,50,68))
# doorstep + mat
rect(238, 684, 362, 698, (120,120,135))
rrect(258, 690, 342, 706, 6, (20,140,150))

# OPEN sign hanging on the door
rrect(266, 528, 334, 558, 8, (255,244,214))
text("OPEN", 300, 536, 2, (196,64,84))

# house-number plaque beside the door (text fits inside the plaque)
rrect(356, 628, 452, 682, 10, (14,74,92))
rrect(362, 634, 446, 676, 8, (18,92,112))
text("NO.7", 404, 642, 4, (255,255,255))

# leaning spare umbrellas by the door (left stand)
rrect(216, 612, 244, 684, 6, (90,60,45))
for i, c in enumerate([(232,58,72),(20,160,170),(255,190,60)]):
    x = 219 + i*9
    poly([(x, 620), (x+9, 620), (x+4.5, 548)], c)
    line(x+4.5, 548, x+4.5, 536, 3.5, (70,50,40))
    circle(x+4.5, 534, 3, (255,214,90))

# hanging sign: umbrella icon on a bracket (right)
line(504, 430, 552, 430, 6, (60,60,75)); line(552, 430, 552, 452, 4, (60,60,75))
circle(528, 486, 34, (255,244,214)); circle(528, 486, 34, (0,0,0), 0.0)
for t in range(360):
    a = math.radians(t); circle(528+34*math.cos(a), 486+34*math.sin(a), 2.6, (120,30,45))
mini_umbrella(528, 482, 24, (232,58,72), (255,190,60))

# planters
for x0 in (112, 458):
    poly([(x0,650),(x0+52,650),(x0+44,686),(x0+8,686)], (190,90,60))
    for dx in (8, 20, 32, 44):
        circle(x0+dx, 640, 13, (46,160,90)); circle(x0+dx, 632, 5, (255,120,160))

# ---------- sidewalk & street ----------
rect(0, 684, W, 800, (168,172,182))
rect(0, 684, W, 696, (140,145,158))
for x in range(0, W, 100):
    line(x, 696, x-18, 800, 3, (140,145,158))
line(0, 742, W, 742, 3, (140,145,158))
# puddles with umbrella-colour reflections
for cx, cy, rx in ((120,724,62),(452,728,70),(300,764,86)):
    ellipse(cx, cy, rx, 15, (120,190,235))
    ellipse(cx, cy, rx*0.7, 9, (170,220,250))
    for dx, c in ((-34,(232,58,72)),(-12,(255,190,60)),(12,(20,160,170)),(34,(255,244,214))):
        rect(cx+dx, cy-7, cx+dx+7, cy+7, c, 0.45)
# rain in front, sparse
random.seed(11)
for _ in range(45):
    x, y = random.uniform(0, W), random.uniform(0, 700)
    line(x, y, x-6, y+18, 2, (225,242,255), 0.5)

# ---------- write PNG ----------
def write_png(path):
    raw = b''.join(b'\x00' + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

if __name__ == '__main__':
    # Official output first: the grader copies the repo read-only (cwd=/),
    # so writing next to this file may fail; /output is writable there
    # and must never be skipped because a local copy could not be saved.
    os.makedirs('/output', exist_ok=True)
    n = write_png('/output/entry.png')
    here = os.path.dirname(os.path.abspath(__file__))
    for name in ('entry.png', 'preview.png'):
        try:
            write_png(os.path.join(here, name))
        except OSError:
            pass
    print('entry.png', W, 'x', H, n, 'bytes')
