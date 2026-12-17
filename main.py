import math, os, struct, zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)
FONT = {
"A": ["01110","10001","10001","11111","10001","10001","10001"],
"F": ["11111","10000","10000","11110","10000","10000","10000"],
"L": ["10000","10000","10000","10000","10000","10000","11111"],
"O": ["01110","10001","10001","10001","10001","10001","01110"],
"S": ["01111","10000","10000","01110","00001","00001","11110"],
"T": ["11111","00100","00100","00100","00100","00100","00100"],
"U": ["10001","10001","10001","10001","10001","10001","01110"],
"R": ["11110","10001","10001","11110","10100","10010","10001"],
"1": ["00100","01100","00100","00100","00100","00100","01110"],
"!": ["00100","00100","00100","00100","00100","00000","00100"],
" ": ["00000"] * 7,
}

def rect(x, y, w, h, c):
    x, y, w, h = int(x*S), int(y*S), int(w*S), int(h*S)
    x0, x1 = max(0, x), min(W, x+w)
    if x1 <= x0: return
    row = bytes(c) * (x1-x0)
    for yy in range(max(0, y), min(H, y+h)):
        i = (yy*W + x0) * 3
        buf[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
        t = (yy/S - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        rect(cx-dx, yy/S, dx*2, 1/S+0.6, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        y = yy/S; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(a, y, b-a, 1/S+0.6, c)

def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1)*S))
    for i in range(n+1):
        t = i/n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, c)

def arc(cx, cy, r, a1, a2, w, c):
    n = 90; prev = None
    for i in range(n+1):
        a = math.radians(a1 + (a2-a1)*i/n)
        p = (cx + r*math.cos(a), cy + r*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

def text(x, y, s, scale, c, align="left"):
    w = len(s)*6*scale - scale
    if align == "center": x -= w/2
    for ch in s.upper():
        for r, row in enumerate(FONT.get(ch, FONT[" "])):
            for col, bit in enumerate(row):
                if bit == "1": rect(x+col*scale, y+r*scale, scale, scale, c)
        x += 6*scale

CREAM = (255, 246, 226); INK = (43, 48, 58)

def scene():
    # teal tiled kitchen
    rect(0, 0, 1024, 1024, (168, 216, 208))
    for x in range(0, 1024, 128): rect(x, 0, 4, 760, (146, 196, 188))
    for y in range(0, 760, 128): rect(0, y, 1024, 4, (146, 196, 188))
    rect(0, 760, 1024, 264, (222, 170, 112))  # wooden counter
    rect(0, 748, 1024, 16, (178, 128, 78))
    for x in range(64, 1024, 170): rect(x, 800, 4, 224, (202, 148, 92))
    # oven with warm glow, left
    rect(48, 430, 250, 318, (84, 96, 110))
    rect(72, 500, 202, 190, (52, 58, 70))
    ellipse(173, 620, 78, 52, (244, 145, 54))
    ellipse(173, 632, 48, 32, (250, 196, 76))
    rect(72, 462, 202, 16, (196, 205, 212))
    for i in range(3): ellipse(105+i*68, 725, 17, 17, (196, 205, 212))
    # shelf + jars, right
    rect(740, 250, 240, 14, (146, 96, 58))
    for i, col in enumerate([(214,84,74),(250,196,76),(52,168,164)]):
        x = 765 + i*72
        rect(x, 185, 50, 65, col); rect(x-3, 172, 56, 16, (104, 62, 38))
    # chalkboard sign
    rect(700, 52, 280, 92, (104, 62, 38))
    rect(712, 64, 256, 68, (52, 74, 72))
    text(840, 84, "1ST LOAF!", 4.4, CREAM, "center")
    # flour sack, bottom right
    poly([(845, 900), (975, 900), (955, 775), (865, 775)], (240, 228, 200))
    poly([(865, 775), (955, 775), (945, 740), (875, 740)], (226, 210, 178))
    ellipse(910, 738, 42, 16, (255, 252, 245))
    text(910, 828, "FLOUR", 3.2, (146, 96, 58), "center")
    # rolling pin on counter
    line(110, 738, 310, 722, 30, (222, 170, 112))
    line(78, 741, 112, 738, 15, (146, 96, 58)); line(305, 723, 340, 720, 15, (146, 96, 58))

    # ---- tiny earnest robot, center ----
    # legs / feet
    rect(455, 800, 34, 70, (120, 134, 148)); rect(545, 800, 34, 70, (120, 134, 148))
    ellipse(462, 888, 52, 20, (214, 84, 74)); ellipse(572, 888, 52, 20, (214, 84, 74))
    # body
    rect(400, 610, 235, 215, (226, 233, 238))
    ellipse(517, 610, 118, 36, (226, 233, 238))
    ellipse(517, 825, 118, 36, (206, 216, 224))
    # apron
    poly([(440, 645), (595, 645), (620, 825), (415, 825)], (250, 196, 76))
    rect(478, 745, 80, 58, (236, 176, 58))
    # belly dial + buttons
    ellipse(517, 700, 30, 30, (52, 168, 164)); ellipse(517, 700, 17, 17, CREAM)
    line(517, 700, 530, 688, 6, (214, 84, 74))
    # arms raised, holding the board overhead
    line(415, 650, 298, 405, 42, (170, 182, 192))
    line(620, 650, 738, 405, 42, (170, 182, 192))
    ellipse(292, 398, 34, 34, (196, 205, 212))
    ellipse(745, 398, 34, 34, (196, 205, 212))
    # head
    rect(395, 385, 245, 215, (238, 242, 245))
    ellipse(517, 385, 123, 40, (238, 242, 245))
    ellipse(517, 600, 123, 40, (220, 228, 234))
    rect(365, 465, 34, 80, (214, 84, 74)); rect(636, 465, 34, 80, (214, 84, 74))
    # face screen
    rect(425, 420, 185, 145, (43, 58, 74))
    ellipse(517, 420, 93, 28, (43, 58, 74)); ellipse(517, 565, 93, 28, (43, 58, 74))
    # proud eyes looking up at loaf; one winking with effort
    ellipse(475, 478, 24, 30, CREAM); ellipse(562, 478, 24, 30, CREAM)
    ellipse(475, 464, 11, 13, INK); ellipse(562, 464, 11, 13, INK)
    ellipse(479, 459, 4, 4, (255,255,255)); ellipse(566, 459, 4, 4, (255,255,255))
    arc(475, 470, 30, 195, 330, 7, (250, 196, 76))
    arc(562, 470, 30, 195, 330, 7, (250, 196, 76))
    # open grin
    poly([(478, 528), (558, 528), (540, 558), (496, 558)], CREAM)
    ellipse(448, 522, 20, 11, (244, 154, 140)); ellipse(590, 522, 20, 11, (244, 154, 140))
    # tilted chef hat, flour-dusted
    poly([(430, 380), (610, 355), (600, 300), (445, 322)], CREAM)
    ellipse(462, 322, 58, 44, CREAM); ellipse(540, 300, 66, 50, CREAM); ellipse(605, 322, 50, 40, CREAM)
    ellipse(500, 292, 34, 18, (255, 255, 255))
    # flour dust on robot
    for (x, y, r) in [(430,640,20),(600,760,24),(470,815,16),(620,430,14),(420,500,12)]:
        ellipse(x, y, r, r*0.55, (255, 252, 245))

    # ---- board + hilariously lopsided sourdough, overhead ----
    poly([(215, 388), (825, 342), (835, 374), (225, 424)], (178, 128, 78))
    poly([(215, 388), (825, 342), (828, 357), (218, 404)], (202, 148, 92))
    # loaf: tall proud left dome, sagging right cheek spilling over board edge
    ellipse(455, 272, 205, 105, (222, 154, 78))
    ellipse(635, 305, 145, 84, (214, 140, 66))
    ellipse(740, 362, 74, 58, (206, 128, 58))   # sagging cheek
    ellipse(765, 414, 40, 32, (198, 118, 52))   # drip over edge
    poly([(285, 352), (690, 318), (770, 372), (720, 392), (330, 388)], (214, 140, 66))
    ellipse(430, 245, 145, 66, (236, 176, 102))  # highlight dome
    # scoring slashes, uneven
    arc(380, 245, 58, 200, 320, 11, (255, 240, 205))
    arc(500, 228, 45, 205, 315, 10, (255, 240, 205))
    arc(610, 268, 36, 210, 300, 9, (255, 240, 205))
    # flour dusting on loaf + falling flour / crumbs
    for (x, y, r) in [(360,210,32),(520,190,26),(650,250,22),(300,280,18)]:
        ellipse(x, y, r, r*0.45, (255, 252, 245))
    for (x, y, r) in [(250,540,9),(790,560,10),(720,610,7),(300,620,7),
                      (660,540,6),(380,560,6),(835,500,8),(205,480,7)]:
        ellipse(x, y, r, r, (255, 252, 245))
    for (x, y) in [(760, 640), (800, 700), (735, 730)]:
        ellipse(x, y, 13, 9, (198, 118, 52))
    # hands gripping board ends, drawn last so the hold reads clearly
    ellipse(292, 420, 32, 28, (196, 205, 212))
    ellipse(748, 400, 32, 28, (196, 205, 212))
    for i in range(3):
        line(272+i*18, 408, 272+i*18, 430, 5, (150, 162, 174))
        line(728+i*18, 388, 728+i*18, 410, 5, (150, 162, 174))
    # proud sparkles
    for (x, y) in [(180, 250), (860, 330), (250, 150)]:
        line(x-26, y, x+26, y, 8, (250, 196, 76))
        line(x, y-26, x, y+26, 8, (250, 196, 76))

def save(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y*S+dy)*W + x*S)*3
                for dx in range(S):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            raw += bytes((r//4, g//4, b//4))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f: f.write(png)

def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save(os.path.join(out_dir, "entry.png"))

if __name__ == "__main__":
    main()
