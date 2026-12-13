#!/usr/bin/env python3
"""Render entry.png: a cat insisting it is innocent. Stdlib only."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy)-R, int(cy)+R+1):
        for x in range(int(cx)-R, int(cx)+R+1):
            dx, dy = x-cx, y-cy
            u, v = dx*cr+dy*sr, -dx*sr+dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                set_px(x, y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                set_px(x, y, c)

def thick_line(x1, y1, x2, y2, w, c):
    n = int(math.hypot(x2-x1, y2-y1)) + 1
    for i in range(n+1):
        t = i / n
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, c)

CREAM=(250,240,220); FLOOR=(232,205,170); SOIL=(92,64,44); DARK=(58,40,30)
ORANGE=(240,145,60); ORANGE_D=(214,112,40); WHITE=(255,252,246); PINK=(244,150,160)
GREEN=(70,160,90); TERRA=(196,96,64); TERRA_D=(164,74,48); LEAF=(86,158,84)

# background: wall + floor
for y in range(H):
    c = CREAM if y < 760 else FLOOR
    for x in range(W):
        set_px(x, y, c)
thick_line(0, 760, W, 760, 6, (214,186,148))

# overturned pot, left, spilling soil
ellipse(250, 800, 190, 46, SOIL)
ellipse(330, 820, 150, 36, SOIL)
poly([(120,690),(300,640),(330,760),(150,800)], TERRA)
poly([(120,690),(300,640),(312,682),(134,728)], TERRA_D)
ellipse(310, 700, 34, 66, DARK, rot=0.5)
# broken leaves from the pot
for (lx, ly, r) in [(360,700,0.7),(410,740,1.1),(330,650,0.3),(450,780,1.4)]:
    ellipse(lx, ly, 52, 20, LEAF, rot=r)
    thick_line(lx-40*math.cos(r), ly-40*math.sin(r), lx+40*math.cos(r), ly+40*math.sin(r), 5, (60,120,60))

# tail behind the body, curling out to the left, tip muddy
for t in range(41):
    a = math.pi * (0.55 + t/40*0.75)
    circle(700+225*math.cos(a), 780+95*math.sin(a), 29, ORANGE)
circle(478, 838, 29, SOIL)

# cat body, sitting right of centre
ellipse(700, 700, 185, 190, ORANGE)
ellipse(700, 745, 110, 130, WHITE)          # chest
for sx in (575, 825):                        # body stripes
    for sy in (640, 700, 760):
        ellipse(sx, sy, 34, 12, ORANGE_D, rot=0.4 if sx < 700 else -0.4)
# front legs; right paw raised, muddy
ellipse(625, 855, 42, 60, ORANGE)
ellipse(625, 905, 52, 26, WHITE)
thick_line(775, 745, 852, 655, 72, ORANGE)
ellipse(862, 648, 48, 40, SOIL, rot=-0.5)    # the guilty paw, held up
for dx, dy in [(-30,-34),(-4,-44),(24,-38)]:
    ellipse(862+dx, 648+dy, 13, 17, SOIL, rot=-0.3)

# pawprint arc in front: spilled soil -> the cat's white foot
def paw(cx, cy, s, rot):
    ellipse(cx, cy, 30*s, 24*s, SOIL, rot=rot)
    for dx, dy in [(-34,-26),(-12,-38),(12,-38),(34,-26)]:
        cr, sr = math.cos(rot), math.sin(rot)
        ellipse(cx+(dx*cr-dy*sr)*s, cy+(dx*sr+dy*cr)*s, 11*s, 15*s, SOIL, rot=rot)

for (x, y, s, r) in [(415,880,0.95,0.45),(500,915,1.05,0.2),(590,935,1.1,0.0)]:
    paw(x, y, s, r)
ellipse(640, 918, 30, 14, SOIL, rot=0.2)     # mud smear on the white foot

# head, tilted, huge eyes straight at the viewer
HX, HY, TILT = 700, 420, 0.16
def hp(dx, dy):
    cr, sr = math.cos(TILT), math.sin(TILT)
    return HX+dx*cr-dy*sr, HY+dx*sr+dy*cr
for sgn in (-1, 1):                          # ears
    poly([hp(sgn*70,-120), hp(sgn*165,-235), hp(sgn*185,-70)], ORANGE)
    poly([hp(sgn*95,-125), hp(sgn*150,-200), hp(sgn*160,-95)], PINK)
ellipse(HX, HY, 205, 180, ORANGE, rot=TILT)
for dx in (-60, 0, 60):                      # forehead stripes
    x, y = hp(dx, -150); ellipse(x, y, 13, 34, ORANGE_D, rot=TILT)
for sgn in (-1, 1):                          # blush cheeks
    cx2, cy2 = hp(sgn*140, 55); ellipse(cx2, cy2, 34, 20, (248,178,150), rot=TILT)
mx, my = hp(0, 95); ellipse(mx, my, 105, 72, WHITE, rot=TILT)   # muzzle
for (sx2, sy2) in [(660,690),(725,725),(690,790)]:   # soil speckles on chest
    circle(sx2, sy2, 7, SOIL)
for sgn in (-1, 1):                          # enormous innocent eyes
    ex, ey = hp(sgn*82, -25)
    ellipse(ex, ey, 56, 66, WHITE, rot=TILT)
    ellipse(ex, ey+4, 40, 52, GREEN, rot=TILT)
    ellipse(ex, ey+4, 17, 40, DARK, rot=TILT)
    circle(ex-14, ey-20, 13, WHITE)
    circle(ex+12, ey+22, 7, WHITE)
    bx, by = hp(sgn*82, -108)                # raised brows
    thick_line(bx-42, by+14, bx, by-8, 11, ORANGE_D)
    thick_line(bx, by-8, bx+42, by+14, 11, ORANGE_D)
nx, ny = hp(0, 55); poly([(nx-20,ny-12),(nx+20,ny-12),(nx,ny+16)], PINK)  # nose
thick_line(nx, ny+16, nx, ny+38, 6, DARK)
for sgn in (-1, 1):                          # small o mouth + whiskers
    thick_line(nx, ny+38, nx+sgn*30, ny+58, 6, DARK)
    for wy in (30, 55, 80):
        x1, y1 = hp(sgn*80, wy); x2, y2 = hp(sgn*235, wy-18)
        thick_line(x1, y1, x2, y2, 5, (190,170,150))
# halo, slightly crooked
for t in range(73):
    a = t/72*2*math.pi
    x, y = hp(150*math.cos(a), -268+34*math.sin(a))
    circle(x, y, 11, (245,196,66))

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)

raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out_dir = "/output" if os.path.isdir("/output") else "."
out_path = os.path.join(out_dir, "entry.png")
with open(out_path, "wb") as fh:
    fh.write(png)
print(out_path, W, H, len(png), "bytes")
