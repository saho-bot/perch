import sys, os, math, functools, subprocess, numpy as np

import skia as s, cv2
from math import sin, cos, pi, exp

cv2.setNumThreads(1)
v = "v" in sys.argv
W, H = (1080, 1920) if v else (1920, 1080)
fps = 30
INK = 0xFF0C1231
BLUE = 0xFF3252EE
WHT = 0xFFFFFFFF
SKY = 0xFFE9F1FF
GOLD = 0xFFFFAD29
GREY = 0xFF536082
PALE = 0xFFD3E1FF
RUST = 0xFFB03421


def color(k, a):
    return (int(255 * min(1, max(0, a))) << 24) | (k & 0xFFFFFF)


def sat(x):
    return min(1, max(0, x))


def e(x):
    x = sat(x)
    return x * x * x * (10 + x * (-15 + 6 * x))


def E(a, b):
    return e((T - a) / (b - a))


def pop(x):
    x = sat(x)
    return 1 - (1 - x) ** 3 * cos(5.7 * x)


def P(a, d=0.52):
    return pop((T - a) / d)


def mix(a, b, t):
    return a + (b - a) * t


def bez(q, points):
    while len(points) > 1:
        points = [
            (mix(x, X, q), mix(y, Y, q)) for (x, y), (X, Y) in zip(points, points[1:])
        ]
    return points[0]


def paint(k, sw=0):
    p = s.Paint(AntiAlias=True, Color=k)
    if sw:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(sw)
        p.setStrokeCap(s.Paint.kRound_Cap)
        p.setStrokeJoin(s.Paint.kRound_Join)
    return p


def block(x, y, w, h, r, k, sw=0):
    if w <= 0 or h <= 0:
        return
    c.drawRoundRect(s.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), r, r, paint(k, sw))


def dot(x, y, r, k, sw=0):
    if r > 0:
        c.drawCircle(x, y, r, paint(k, sw))


def path(pts, k, sw=0):
    p = s.Path()
    p.moveTo(*pts[0])
    for a in pts[1:]:
        if len(a) == 2:
            p.lineTo(*a)
        elif len(a) == 4:
            p.quadTo(*a)
        else:
            p.cubicTo(*a)
    if sw == 0:
        p.close()
    c.drawPath(p, paint(k, sw))


def start(x=0, y=0, z=1, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(z, z)


def end():
    c.restore()


def shadow(x, y, w, h, r):
    for i in range(8, 0, -1):
        block(x, y + i * 3, w + i * 7, h + i * 6, r + i * 4, 0x0409216E)


def camera(x, y, z, rx, ry, rz):
    start(x, y, z, rz)
    a, b = rx * pi / 180, ry * pi / 180
    m = s.Matrix.MakeAll(
        cos(b),
        sin(b) * sin(a),
        0,
        0,
        cos(a),
        0,
        sin(b) / 1780,
        -sin(a) * cos(b) / 1780,
        1,
    )
    c.concat(m)


names = [
    "inter/Inter_700Bold",
    "inter/Inter_400Regular",
    "fraunces/Fraunces_400Regular_Italic",
    "dm-mono/DMMono_400Regular",
    "fraunces/Fraunces_700Bold",
]
faces = [
    s.Typeface.MakeFromFile(
        os.path.join(os.environ.get("PERCH_FONTS", "fonts"), k + ".ttf")
    )
    for k in names
]


@functools.lru_cache(None)
def font(i, n):
    f = s.Font(faces[i], n)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(s.FontHinting.kNone)
    return f


def text(msg, x, y, n, k=INK, i=0, align=0, tr=None):
    f = font(i, n)
    sp = ([-0.060, -0.04, -0.048, 0, -0.04][i] if tr == None else tr) * n
    ln = f.measureText(msg) + max(len(msg) - 1, 0) * sp
    x -= (align + 1) * ln / 2
    y += n * 0.35
    p = paint(k)
    for l in msg:
        if l != " ":
            c.drawString(l, x, y, f, p)
        x += f.measureText(l) + sp
    return ln


def label(msg, x, y, n=27, k=INK):
    text(msg, x, y, n, k, 3, 0, 0.045)


def sky(k=SKY):
    c.clear(k)
    if k == SKY:
        p = s.Paint()
        p.setShader(
            s.GradientShader.MakeRadial(
                (W * 0.46, H * 0.37),
                1160,
                [0xFFF9FBFF, 0xFFE7EFFF, 0xFFCEDFFF],
                [0, 0.57, 1],
            )
        )
        c.drawPaint(p)


def logo(x, y, size, blink=1):
    start(x, y, size / 96)
    path([(29, -17), (48, -10), (28, -1)], 0xFFFF9B21)
    path([(-23, 4), (-46, 34), (3, 19)], INK)
    c.drawOval(s.Rect.MakeXYWH(-26, -34, 62, 66), paint(INK))
    block(21.3, -14.7, 8.6, max(0.9, 8.6 * blink), 5, WHT)
    end()


def cursor(x, y, z=1, angle=0, click=-9):
    q = sat((T - click) / 0.42)
    if 0 < q < 1:
        dot(x, y, 84 * q, color(GOLD, 1 - q), 10 * (1 - q))
    start(x, y, z * (1 - 0.21 * sin(pi * q)), angle)
    p = [(0, 0), (9, 100), (35, 76), (58, 119), (80, 107), (56, 64), (92, 60), (0, 0)]
    path(p, WHT)
    path(p, INK, 6)
    end()


@functools.lru_cache(114)
def birdim(n):
    n = min(n, last)
    im = cv2.imread(f"flight/bird{n:04}.png", -1)
    im[:, :, :3] = cv2.GaussianBlur(im[:, :, :3], (5, 5), 1.08)
    return s.Image.fromarray(im, colorType=s.ColorType.kBGRA_8888_ColorType)


def bird(x, y, sz, t, angle=0):
    start(x, y, 1, angle)
    im = birdim(max(1, min(110, round(t * 30) + 1)))
    c.drawImageRect(
        im,
        s.Rect.MakeXYWH(-sz * 0.5, -sz * 0.5, sz, sz),
        s.SamplingOptions(s.FilterMode.kLinear),
    )
    end()


def trail(fn, t, life=0.52, thick=32):
    for i in range(70):
        a = t - life + life * i / 70
        b = a + life / 70
        if a >= 0:
            path(
                [fn(a), fn(b)], GOLD if i < 25 else BLUE, thick * (0.08 + 0.92 * i / 70)
            )


def appframe(w, h, header=""):
    shadow(0, 0, w, h, 45)
    block(0, 0, w, h, 46, WHT)
    block(0, 0, w, h, 46, 0xFFC9D5F0, 3)
    for i, k in enumerate([0xFFFC7458, 0xFFFFC451, 0xFF5AC787]):
        dot(-w / 2 + 47 + 32 * i, -h / 2 + 40, 10, k)
    if header:
        text(header, 0, -h / 2 + 39, 26, GREY, 1)


def card(i):
    appframe(820, 570, ["Draft", "Inbox", "Notes", "Menu", "New chat"][i % 5])
    if i % 5 == 4:
        logo(0, -80, 124)
        text("Ask anything", 0, 27, 52)
        block(0, 162, 680, 100, 55, SKY)
        dot(281, 162, 35, BLUE)
        text("↑", 281, 161, 40, WHT)
    else:
        text(
            ["Dear team,", "21 messages", "To do", "Dolci"][i % 5],
            -337,
            -103,
            73,
            INK,
            2 if i % 5 == 3 else 0,
            -1,
        )
        for k, w in enumerate([490, 630, 500, 320]):
            block(-336 + w / 2, 6 + 51 * k, w, 21, 12, PALE if k != 1 else 0xFFB4C8FF)


def menu():
    appframe(1040, 760, "caffè  /  menu")
    block(0, 30, 1000, 660, 27, 0xFFFFF9EC)
    text("Caffè Rosa", 0, -193, 114, RUST, 2)
    label("R O M A", 0, -91, 23, RUST)
    for y in [-31, 187]:
        path([(-411, y), (411, y)], 0xFFD5B69A, 2)
    for i, (name, num) in enumerate(
        [("Espresso", "€2"), ("Affogato al caffè", "€6"), ("Cappuccino", "€4")]
    ):
        y = 34 + 90 * i
        text(name, -397, y, 51, 0xFF36211B, 2, -1)
        text(num, 391, y, 43, 0xFF36211B, 1, 1)


def orb(x, y, d):
    dot(x, y + 7, d * 0.52, 0x16253B8D)
    dot(x, y, d * 0.5, WHT)
    dot(x, y, d * 0.5, 0xFFB6CAFA, 2)
    logo(x, y, d * 0.76)


def wordmark(t):
    q = e(t / 0.46)
    start(0, 0, 0.74 if v else 1)
    logo(-326 * q, 0, 278, 1 - abs(sin(pi * sat((t - 1.1) / 0.14))))
    c.save()
    c.clipRect(s.Rect.MakeXYWH(-157, -200, 680 * q, 400))
    text("Perch", -150 - 80 * (1 - q), -6, 220, INK, 0, -1)
    c.restore()
    end()


def title(top, bottom, at):
    for j, a in enumerate([top, bottom]):
        start(
            0,
            (j - 0.55) * 180 + 130 * (1 - E(at + j * 0.105, at + 0.46 + j * 0.105)),
            P(at + j * 0.105, 0.53),
        )
        text(
            a,
            0,
            0,
            min(178, (940 if v else 1580) / (len(a) * 0.52)),
            BLUE if j else INK,
            2 if j else 0,
        )
        end()


def chat(t):
    shadow(0, 0, 880, 650, 62)
    block(0, 0, 880, 650, 62, 0xFFF8FAFF)
    block(0, 0, 880, 650, 62, 0xFFCBD6FA, 3)
    logo(-346, -241, 94)
    text("Perch", -273, -239, 52, INK, 0, -1)
    dot(341, -240, 6, INK)
    dot(318, -240, 6, INK)
    dot(364, -240, 6, INK)
    block(-70, -66, 624, 157, 29, 0xFFFFF6E1)
    text("Affogato al caffè", -342, -65, 52, 0xFF36211B, 2, -1)
    text("€6", 205, -65, 43, INK, 1, 1)
    dot(302, -66, 26, PALE)
    path([(292, -76), (312, -56)], INK, 4)
    path([(312, -76), (292, -56)], INK, 4)
    text("One image attached", -371, 67, 33, BLUE, 1, -1)
    block(0, 194, 780, 126, 65, WHT)
    block(0, 194, 780, 126, 65, 0xFFC0CDFB, 3)
    a = "What’s an affogato?"[: int(19 * sat((t - 0.2) / 1.07))]
    l = text(a, -335, 192, 46, INK, 1, -1)
    if t < 1.5:
        block(-329 + l, 195, 4, 58, 1, BLUE)
    dot(321, 194, 47 * P(11.7, 0.32), BLUE)
    path([(303, 193), (321, 175), (339, 193)], WHT, 5)
    path([(321, 175), (321, 213)], WHT, 5)


def dessert(t):
    # The coffee stream draws on as a continuous curve from the top of frame.
    q = e(t / 0.65)
    k = pop(t / 0.56)
    start(0, 67 * (1 - k), k, -8 * (1 - k))
    block(0, 235, 340, 19, 10, 0x22001049)
    block(0, 177, 25, 99, 12, BLUE)
    block(0, 220, 198, 17, 10, BLUE)
    dot(-51, -40, 103, 0xFFFFD576)
    dot(69, -49, 95, 0xFFFFB93F)
    dot(1, -131, 102, 0xFFFFE9A9)
    for x, y in [(-50, -152), (-33, -167), (53, -97), (-73, -39), (72, -47)]:
        dot(x, y, 6, 0xFFEEB55B)
    path([(-201, -40), (-190, 220, 190, 220, 201, -40)], BLUE)
    path([(-164, 4), (-143, 91, -72, 104)], 0xFFA1C4FF, 12)
    block(0, -40, 433, 24, 11, 0xFF5E7AFF)
    end()
    if 0.24 < t < 2.22:
        a = e((t - 0.24) / 0.45)
        b = e((t - 1.7) / 0.52)
        path(
            [
                (120, -1300 + 1080 * b),
                (120, -730 + 480 * b, 8, -410 + 154 * b, 8, -1300 + 1083 * a),
            ],
            0xFF783315,
            27,
        )
    if t > 0.67:
        start(0, -216, pop((t - 0.67) / 0.42))
        path(
            [
                (-96, 56),
                (-74, -40, 72, -48, 97, 61),
                (65, 45, 82, 109, 49, 107),
                (11, 101, 47, 44, 3, 52),
                (-34, 58, -76, 40, -96, 56),
            ],
            0xFF7F3619,
        )
        end()


def scene():
    sky()
    if T < 1.82:
        q = E(1.46, 1.87)
        camera(-140 * q, 0, (0.86 if v else 1) * (1 - 0.4 * q), q * 22, q * -42, q * -9)
        text("Need", -194 - 130 * (1 - E(0, 0.47)), 0, 173, INK)
        z = P(0.28, 0.53)
        start(249, 0, z, -9 * (1 - z))
        block(0, 0, 394, 245, 125, BLUE)
        text("AI?", 0, -3, 172, WHT)
        end()
        a = E(0.62, 1.33)
        cursor(
            *bez(a, [(980, 1090), (955, -130), (524, 295), (360, 73)]), 1.25, -8, 1.32
        )
        end()
    elif T < 4.5:
        f = T - 1.82
        out = E(3.99, 4.5)
        for i in reversed(range(15)):
            d = i - (f * 4.35 - 1.2)
            if d < -1.12:
                continue
            z = (0.99 if v else 1.17) / (1 + 0.40 * d)
            x = -sin(d * 0.6) * 305 + max(0, -d) ** 2 * 1760
            y = -d * 78 - 172 + 150 * cos(0.62 * d) + out * 1650
            camera(
                x,
                y,
                z,
                9 + 13 * cos(d * 0.46),
                -25 + 8 * sin(f * 5),
                -7 + 12 * sin(f * 3 + d * 0.39),
            )
            card(i)
            end()
        start(0, (554 if v else 350) + 300 * out, 1 if v else 1.15)
        block(0, 0, 796, 143, 72, INK)
        text("Another tab?" if T < 3.1 else "Another tab.", 0, 0, 84, WHT)
        end()
    elif T < 8.6:
        t = T - 4.5
        if t < 1.55:
            q = E(5.48, 6.01)
            start(0, -135 - q * H * 1.08, 1 + q * 0.58, -12 * q)
            title("Keep your", "place.", 4.44)
            end()

        def route(x):
            return (
                bez(
                    x / 1.62,
                    [(-W * 0.81, 468), (-W * 0.22, 463), (W * 0.74, 51), (0, -214)],
                )
                if x < 1.62
                else bez(
                    sat((x - 1.62) / 1.54),
                    [(0, -214), (-W * 0.59, -339), (W * 0.24, 416), (0, 0)],
                )
            )

        if t < 3.68:
            trail(route, t, 0.5 * (1 - e((t - 2.83) / 0.65)), 43)
        x, y = route(t)
        if t < 3.17:
            bird(
                x,
                y,
                310 + 590 * e(t / 1.42) - 553 * e((t - 2.22) / 0.96),
                t,
                10 * sin(t * 4),
            )
        else:
            start(0, 0, 1 + 8 * E(8.25, 8.72), -16 * E(8.25, 8.75))
            wordmark(t - 3.17)
            end()
        dot(-W * 0.12, 0, 1340 * E(8.26, 8.6), BLUE)
    elif T < 11.96:
        t = T - 8.6
        sky(BLUE)
        q = E(8.57, 9.39)
        b = E(9.84, 10.6)
        j = E(11.62, 12)
        camera(
            (1 - q) * W * 0.72 + (-5 if v else -76) * b,
            -120 * b - (1 - q) * 340,
            (0.85 if v else 0.97) * q * (1 + (0.035 if v else 0.27) * b),
            -24 * (1 - q) + 3 * b,
            33 * (1 - q) - 5 * b,
            13 * (1 - q) - 2 * b,
        )
        menu()
        if T >= 10.45:
            g = E(10.45, 11.37)
            w = 832 * g + 2
            h = 120 * g + 2
            block(-420 + w / 2, 59 + h / 2, w, h, 9, 0x2E3056EF)
            block(-420 + w / 2, 59 + h / 2, w, h, 9, BLUE, 4)
            for a in [0, w]:
                for l in [0, h]:
                    dot(-420 + a, 59 + l, 7, BLUE)
        u = E(9.67, 10.39)
        x, y = bez(u, [(452, 266), (200, -154), (-537, -136), (-420, 59)])
        orb(452, 266, 124 * (1 - u))
        if t > 0.72:
            if T > 10.45:
                x, y = -420 + 832 * g, 59 + 120 * g
            cursor(x, y, 0.8, 0, 9.69)
        end()
        if v:
            text("Snip what you need.", 0, -643, 82, WHT)
        else:
            start(-698, -72, 0.86 * P(8.97, 0.55) * (1 - b))
            text("Snip.", 0, 0, 126, WHT, 2)
            end()
        dot(0, 0, j * 1250, SKY)
    elif T < 14.42:
        q = E(11.94, 12.47)
        out = E(14.02, 14.42)
        camera(
            0,
            (1 - q) * 1090 - 1330 * out,
            (0.99 if v else 1.28) + 0.09 * E(12.35, 13.96),
            22 * (1 - q),
            12 - 18 * q,
            10 * (1 - q) + 13 * out,
        )
        chat(T - 12)
        cursor(
            *bez(E(12.94, 13.92), [(910, 1050), (476, 229), (395, 330), (324, 195)]),
            0.82,
            -4,
            13.92,
        )
        end()
    elif T < 18.55:
        t = T - 14.42
        q = E(14.41, 14.94)
        out = E(18.06, 18.55)
        start(0, -H * 0.92 * out)
        if v:
            start(0, -327, q)
        else:
            start(-420, 0, q)
        dessert(t)
        end()
        start(0 if v else 327, 207 if v else 0, q)
        logo(-330, -176, 92)
        text("Perch", -259, -174, 54, INK, 0, -1)
        for i, a in enumerate(
            ["Vanilla gelato", "with hot espresso", "poured over it."]
        ):
            z = E(14.56 + i * 0.145, 14.96 + i * 0.145)
            text(
                a,
                -366,
                -35 + i * 101 + 51 * (1 - z),
                83,
                color(BLUE if i == 1 else INK, z),
                2 if i == 1 else 1,
                -1,
            )
        end()
        label("ILLUSTRATIVE REPLY", 0, 590 if v else 442, 22, GREY)
        end()
    elif T < 21.5:
        t = T - 18.55
        sky(BLUE)
        a = E(18.55, 19.05)
        b = E(20.98, 21.51)
        start(0, (1 - a) * 810 - b * 1350)
        text("Pick your model.", 0, -384, 105 if v else 130, WHT)
        camera(0, 81, 1 if v else 1.08, -8, 9 - 18 * e(t / 2.9), -4 + 7 * e(t / 2.9))
        block(0, 0, 841, 192, 99, WHT)
        idx = E(19.13, 19.69) + E(19.97, 20.53)
        for i, n in enumerate(["OpenAI", "Claude", "Ollama"]):
            d = i - idx
            start(0, 203 * d, 1 - 0.21 * abs(d))
            text(
                n,
                0,
                0,
                113,
                INK if abs(d) < 0.48 else color(WHT, 0.66 * (1 - sat(abs(d) - 1))),
            )
            end()
        dot(312, 0, 31, BLUE)
        path([(299, 0), (308, 9), (325, -10)], WHT, 6)
        end()
        end()
    elif T < 23.5:
        sky(WHT)
        p = E(23.01, 23.5)
        start(0, 0, 1 + 1.5 * p, 6 * p)
        title("One screenshot.", "Only when you ask.", 21.42)
        end()
        dot(0, 0, 1330 * p, SKY)
    else:
        sky(SKY)
        t = T - 23.5

        def route(x):
            return bez(
                sat(x / 1.56),
                [(-W * 0.85, -650), (-200, 770), (W * 0.74, -458), (0, -72)],
            )

        if t < 1.63:
            trail(route, t, 0.27 * (1 - e((t - 1.20) / 0.43)), 37)
            bird(
                *route(t), 418 + 546 * sin(pi * sat(t / 1.6)), t * 2.18, -8 * cos(t * 5)
            )
        else:
            start(0, -72)
            wordmark(t - 1.63)
            end()
        a = E(25.6, 26.08)
        text(
            "github.com/saho-bot/perch",
            0,
            137 + 65 * (1 - a),
            48 if v else 55,
            color(BLUE, a),
            3,
            0,
            -0.049,
        )
        text("Free and open source", 0, 224 + 65 * (1 - a), 37, color(GREY, a), 1)


last = 110
preview = "preview" in sys.argv
scale = 0.32 if preview else 1
w, h = int(W * scale), int(H * scale)
surface = s.Surface(w, h)
if preview:
    items = [
        0.9,
        2.21,
        3.41,
        5.3,
        6.01,
        6.93,
        8.12,
        9.6,
        11.49,
        13.78,
        15.66,
        17.3,
        19.77,
        20.7,
        22.52,
        24.52,
        26.4,
        27.3,
    ]
    sheet = []
else:
    target = "Perch-Launch" + ("-Vertical" if v else "") + ".mp4"
    pipe = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgra",
            "-s",
            f"{w}x{h}",
            "-framerate",
            "30",
            "-i",
            "-",
            "-i",
            "pop.wav",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-crf",
            "15",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            target,
        ],
        stdin=subprocess.PIPE,
    )
    items = np.arange(840) / 30
for T in items:
    c = surface.getCanvas()
    c.save()
    c.scale(scale, scale)
    c.translate(W / 2, H / 2)
    scene()
    c.restore()
    frame = surface.toarray()
    if preview:
        sheet.append(cv2.resize(frame[:, :, :3], (230, 410) if v else (480, 270)))
    else:
        pipe.stdin.write(memoryview(frame))
if preview:
    n = 6 if v else 3
    cv2.imwrite(
        "sheet" + str(v) + ".jpg",
        np.vstack([np.hstack(sheet[i : i + n]) for i in range(0, len(items), n)]),
    )
else:
    pipe.stdin.close()
    sys.exit(pipe.wait())
