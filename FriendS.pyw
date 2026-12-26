"""A Matrix eye that floats on your desktop. Standard library only.

Drag = move, scroll = resize, click = talk, double-click = love,
5 fast clicks = angry, right-click = menu, Esc = quit.
"""

import colorsys
import json
import os
import math
import random
import sys
import time
import tkinter as tk

W, H = 240, 370
CX, CY = W // 2, 120
NAME = "Zane"
KEY = "#010203"   # this exact color turns invisible on Windows
THEMES = {"Matrix": 0.33, "Blood": 0.0, "Ice": 0.55, "Gold": 0.12, "Purple": 0.77}
MEOWS = ["Meow!", "Hi Zane!", "Purrr...", "Feed me, Zane.", "mrrp? 0_0"]
LINES = ["Hi Zane!", "Zane, stretch a bit.", "I can see you.", "Wake up...", "Get back to work.", "Drink some water.",
         "There is no spoon.", "Nice cursor.", "Follow the white rabbit."]


SAVE = os.path.join(os.path.expanduser("~"), ".matrix_eye.json")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
TOP = {"eye": 0, "cat": 224}      # which slice of the drawing each window shows
TALL = {"eye": 240, "cat": 146}


def screens(root):
    """Work area (left, top, right, bottom) of every monitor."""
    found = []
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes as wt

        class Info(ctypes.Structure):
            _fields_ = [("size", wt.DWORD), ("full", wt.RECT),
                        ("work", wt.RECT), ("flags", wt.DWORD)]
        user = ctypes.windll.user32
        proc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HANDLE, wt.HDC,
                                  ctypes.POINTER(wt.RECT), wt.LPARAM)
        user.GetMonitorInfoW.argtypes = [wt.HANDLE, ctypes.c_void_p]

        def add(mon, dc, rect, data):
            info = Info()
            info.size = ctypes.sizeof(info)
            user.GetMonitorInfoW(mon, ctypes.byref(info))
            w = info.work
            found.append((w.left, w.top, w.right, w.bottom))
            return True
        user.EnumDisplayMonitors(None, None, proc(add), 0)
    return found or [(0, 0, root.winfo_screenwidth(), root.winfo_screenheight() - 50)]


def autostart(on=None):
    """Read (on=None) or change 'start when Windows starts'."""
    if sys.platform != "win32":
        return False
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_ALL_ACCESS) as k:
        if on:
            exe = sys.executable.replace("python.exe", "pythonw.exe")
            cmd = f'"{exe}" "{os.path.abspath(__file__)}"'
            winreg.SetValueEx(k, "MatrixEye", 0, winreg.REG_SZ, cmd)
        elif on is False:
            try:
                winreg.DeleteValue(k, "MatrixEye")
            except OSError:
                pass
        try:
            winreg.QueryValueEx(k, "MatrixEye")
            return True
        except OSError:
            return False


class App:
    def __init__(self, root):
        self.root, self.parts = root, []
        saved = {}
        try:
            with open(SAVE) as f:
                saved = json.load(f)
        except (OSError, ValueError):
            pass
        mons = screens(root)
        tall = [i for i, m in enumerate(mons) if m[3] - m[1] > m[2] - m[0]]
        self.screen = tk.IntVar(value=saved.get("screen", tall[0] if tall else 0))
        self.mode = tk.StringVar(value=saved.get("mode", "both"))
        self.auto = tk.BooleanVar(value=autostart())
        self.rain = tk.BooleanVar(value=True)
        self.clock = tk.BooleanVar(value=False)
        for kind in ("eye", "cat"):
            self.parts.append(FloatingEye(tk.Toplevel(root), self, kind))
        self.show()

    def show(self):
        for p in self.parts:
            if self.mode.get() in ("both", p.kind):
                p.root.deiconify()
            else:
                p.root.withdraw()
        self.save()

    def dock(self):
        for p in self.parts:
            p.docked, p.next_trip = True, 0
        self.save()

    def save(self):
        try:
            with open(SAVE, "w") as f:
                json.dump({"mode": self.mode.get(), "screen": self.screen.get()}, f)
        except OSError:
            pass


try:
    from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageTk
except ImportError:
    Image = None          # no Pillow: keep the simple cartoon graphics

S = 2                     # draw at double size, then shrink = smooth edges


def lid(o, grow=0):
    top, low = [], []
    for i in range(41):
        n = i / 20 - 1
        k = max(0, 1 - n * n)
        x = (120 + n * (98 + grow)) * S
        top.append((x, (124 - n * 5 - (58 * o + grow) * k ** .75) * S))
        low.append((x, (124 - n * 5 + (44 * o + grow) * k ** .9) * S))
    return top, low[::-1]


def blank(h, color=(0, 0, 0, 0)):
    return Image.new("RGBA", (240 * S, h * S), color)


def mask_of(size, points):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return m


def soft(img, draw, blur):
    layer = Image.new("RGBA", img.size)
    draw(ImageDraw.Draw(layer))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def iris_art(hue):
    rnd, n = random.Random(7), 96 * S
    img, c = Image.new("RGBA", (n, n)), n / 2
    d = ImageDraw.Draw(img)

    def col(h, sat, v):
        return tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h % 1, sat, v)) + (255,)
    d.ellipse((0, 0, n, n), fill=col(hue, .85, .42))
    for _ in range(900):                               # iris fibres
        a, r0 = rnd.uniform(0, math.tau), rnd.uniform(.25, .7)
        r1, b = r0 + rnd.uniform(.1, .35), a + rnd.uniform(-.08, .08)
        d.line((c + math.cos(a) * c * r0, c + math.sin(a) * c * r0,
                c + math.cos(b) * c * r1, c + math.sin(b) * c * r1),
               fill=col(hue + rnd.uniform(-.05, .05), rnd.uniform(.5, .9), rnd.uniform(.25, .95)))
    soft(img, lambda g: g.ellipse((c * .55, c * .55, c * 1.45, c * 1.45),
                                  outline=(220, 160, 50, 220), width=9 * S), 4 * S)
    soft(img, lambda g: g.ellipse((0, 0, n, n), outline=(8, 12, 10, 255), width=7 * S), 2 * S)
    img.putalpha(mask_of(img.size, [(c + math.cos(t / 30) * c, c + math.sin(t / 30) * c)
                                    for t in range(189)]))
    return img


def ball_art():
    rnd = random.Random(3)
    img = blank(240, (236, 228, 224, 255))
    soft(img, lambda g: g.polygon(sum(lid(1), []), outline=(140, 80, 80, 190), width=18 * S), 9 * S)
    d = ImageDraw.Draw(img)
    for side in (-1, 1):                               # veins
        for _ in range(9):
            x, y = 120 + side * 94, 124 + rnd.uniform(-22, 22)
            for _ in range(9):
                nx, ny = x - side * rnd.uniform(2, 6), y + rnd.uniform(-4, 4)
                d.line((x * S, y * S, nx * S, ny * S), fill=(175, 60, 65, 110), width=S)
                x, y = nx, ny
    return img


def eye_art(ball, iris, o, gx, gy, pupil, red):
    img = blank(240)

    def skin(g):
        g.ellipse((8 * S, 40 * S, 232 * S, 200 * S), fill=(172, 118, 96, 255))
    soft(img, skin, 2 * S)
    soft(img, lambda g: g.line([(x, y - 14 * S) for x, y in lid(1)[0][4:-4]],
                               fill=(95, 55, 48, 200), width=5 * S), 3 * S)   # crease
    top, low = lid(o)
    inner = ball.copy()
    x, y = int((120 + gx) * S - iris.width / 2), int((122 + gy) * S - iris.height / 2)
    inner.alpha_composite(iris, (x, y))
    d = ImageDraw.Draw(inner)
    cx, cy = (120 + gx) * S, (122 + gy) * S
    d.ellipse((cx - pupil * S, cy - pupil * S, cx + pupil * S, cy + pupil * S), fill=(3, 3, 4, 255))
    soft(inner, lambda g: g.line(top, fill=(30, 10, 10, 210), width=17 * S), 6 * S)
    soft(inner, lambda g: (g.ellipse((cx - 19 * S, cy - 21 * S, cx - 6 * S, cy - 9 * S), fill=(255, 255, 255, 245)),
                           g.ellipse((cx + 10 * S, cy + 9 * S, cx + 16 * S, cy + 14 * S), fill=(255, 255, 255, 160))), S)
    if red:
        inner.alpha_composite(blank(240, (200, 0, 0, 70)))
    img.paste(inner, (0, 0), mask_of(img.size, top + low))
    d = ImageDraw.Draw(img)
    d.line(low, fill=(190, 115, 110, 255), width=4 * S)
    d.line(top, fill=(40, 20, 18, 255), width=5 * S)
    rnd = random.Random(11)
    for edge, up, length in ((top, -1, 19), (low[::-1], 1, 8)):     # lashes
        for i in range(2, 39):
            for _ in range(2):
                x, y = edge[i]
                L = length * S * rnd.uniform(.6, 1.2)
                lean = (i - 20) / 24 + rnd.uniform(-.15, .15)
                d.line((x, y, x + lean * L * .6, y + up * L * .7, x + lean * L * 1.2, y + up * L),
                       fill=(18, 10, 8, 255), width=S, joint="curve")
    return img.resize((240, 240), Image.LANCZOS)


def furry(img, shape, base, count, length, flow, rnd):
    """Fill a shape, then cover it with thousands of little hairs."""
    m = mask_of(img.size, shape)
    img.paste(Image.new("RGBA", img.size, base + (255,)), (0, 0), m)
    d, box = ImageDraw.Draw(img), m.getbbox()
    while count:
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        if not m.getpixel((int(x), int(y))):
            continue
        count -= 1
        a = flow(x, y) + rnd.uniform(-.3, .3)
        stripe = .7 if math.sin(x / 13 + math.sin(y / 17) * 2) > .5 else 1.1
        k = stripe * rnd.uniform(.75, 1.35)
        L = length * S * rnd.uniform(.5, 1.3)
        d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L),
               fill=tuple(min(255, int(v * k)) for v in base) + (255,), width=S)


def oval(cx, cy, rx, ry):
    return [((cx + math.cos(t / 20) * rx) * S, (cy + math.sin(t / 20) * ry) * S) for t in range(126)]


def cat_art():
    rnd, fur = random.Random(5), (128, 108, 90)
    body, head = blank(146), blank(146)
    furry(body, oval(120, 120, 48, 40), fur, 2600, 7, lambda x, y: math.pi / 2, rnd)
    furry(body, oval(120, 122, 23, 30), (212, 200, 185), 700, 7, lambda x, y: math.pi / 2, rnd)
    for x in (100, 140):
        furry(body, oval(x, 138, 14, 8), (200, 188, 172), 220, 4, lambda a, b: math.pi / 2, rnd)
    out = lambda x, y: math.atan2(y - 76 * S, x - 120 * S)
    for side in (-1, 1):
        ear = [((120 + side * a) * S, b * S) for a, b in ((43, 58), (41, 18), (10, 40))]
        furry(head, ear, fur, 350, 5, out, rnd)
        ImageDraw.Draw(head).polygon([((120 + side * a) * S, b * S) for a, b in
                                      ((36, 50), (36, 28), (19, 42))], fill=(185, 120, 118, 255))
    furry(head, oval(120, 68, 45, 36), fur, 3000, 7, out, rnd)
    furry(head, oval(120, 86, 22, 14), (222, 212, 198), 600, 5, out, rnd)
    d = ImageDraw.Draw(head)
    d.polygon([(114 * S, 78 * S), (126 * S, 78 * S), (120 * S, 85 * S)], fill=(190, 105, 105, 255))
    d.line([(v * S, w * S) for v, w in ((110, 92), (115, 94), (120, 85), (125, 94), (130, 92))],
           fill=(70, 45, 40, 255), width=S, joint="curve")
    for side in (-1, 1):
        for k in (-1, 0, 1):
            d.line([((120 + side * a) * S, b * S) for a, b in
                    ((14, 87 + k * 3), (40, 84 + k * 7), (68, 87 + k * 11))],
                   fill=(245, 242, 235, 230), width=1, joint="curve")
    return body, head


def cat_frame(art, t, gx, gy, shut, love):
    body, head = art
    img, rnd = blank(146), random.Random(9)
    d, sway = ImageDraw.Draw(img), math.sin(t * 2.5) * 12
    for i in range(46):                                # furry tail
        u = i / 45
        x = 150 + 62 * u - 22 * u * u * u + sway * u * u
        y = 136 + 6 * math.sin(u * 3) - 62 * u * u
        for _ in range(22):
            a, r = rnd.uniform(0, math.tau), rnd.uniform(0, 9 - 3 * u)
            k = .72 if (i // 6) % 2 else 1.1
            d.line((x * S, y * S, (x + math.cos(a) * r) * S, (y + math.sin(a) * r) * S),
                   fill=(int(128 * k), int(108 * k), int(90 * k), 255), width=2 * S)
    img.alpha_composite(body)
    face = head.copy()
    d = ImageDraw.Draw(face)
    for x in (101, 139):
        if shut or love:
            d.arc(((x - 11) * S, 56 * S, (x + 11) * S, 72 * S), 20, 160,
                  fill=(230, 80, 130, 255) if love else (35, 22, 18, 255), width=3 * S)
            continue
        d.ellipse(((x - 13) * S, 55 * S, (x + 13) * S, 76 * S), fill=(35, 22, 18, 255))
        d.ellipse(((x - 11) * S, 57 * S, (x + 11) * S, 74 * S), fill=(196, 170, 52, 255))
        d.ellipse(((x - 7) * S, 59 * S, (x + 7) * S, 72 * S), fill=(150, 180, 60, 255))
        d.ellipse(((x + gx - 3) * S, (58 + gy) * S, (x + gx + 3) * S, (73 + gy) * S), fill=(5, 5, 5, 255))
        d.ellipse(((x - 6) * S, 59 * S, (x - 1) * S, 64 * S), fill=(255, 255, 255, 255))
    img.alpha_composite(face, (0, int(math.sin(t * 2) * 2 * S)))
    return img.resize((240, 146), Image.LANCZOS)


def keyed(img, scale):
    """Hard edges against the invisible colour, so there is no dark fringe."""
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    back = Image.new("RGB", img.size, KEY)
    back.paste(img, (0, 0), img.getchannel("A").point(lambda a: 255 if a > 120 else 0))
    return ImageTk.PhotoImage(back)


class FloatingEye:
    def __init__(self, root, app, kind):
        self.root, self.app, self.kind = root, app, kind
        self.docked = True
        bg = self._make_transparent()
        self.canvas = tk.Canvas(root, width=W, height=TALL[kind], bg=bg, highlightthickness=0)
        self.canvas.pack()

        self.hue = THEMES["Matrix"]
        self.wander = tk.BooleanVar(value=kind == "cat")
        self.rain = app.rain
        self.x = self.tx = root.winfo_screenwidth() // 2 - W // 2
        self.y = self.ty = 0
        self.drag = None
        self.say_text, self.say_until = "", 0
        now = time.monotonic()
        self.next_blink, self.blink_at = now + 2, 0
        self.next_trip, self.last_move = now + 8, now
        self.pointer = (0, 0)
        self.drops = [[x, random.uniform(0, H), random.uniform(1.5, 4)]
                      for x in range(30, W - 20, 20)]

        self.chase = tk.BooleanVar(value=False)
        self.clock = app.clock
        self.scale, self.clicks, self.sparks = 1.0, [], []
        self.love_until = self.angry_until = self.focus_end = 0
        self.cat_text, self.cat_until = f"Hi {NAME}!", time.monotonic() + 6

        self.menu = tk.Menu(root, tearoff=0)
        for name, hue in THEMES.items():
            self.menu.add_command(label=name,
                                  command=lambda h=hue: [setattr(p, "hue", h) for p in app.parts])
        self.menu.add_separator()
        self.menu.add_checkbutton(label="Wander across screens", variable=self.wander)
        self.menu.add_checkbutton(label="Matrix rain", variable=self.rain)
        self.menu.add_checkbutton(label="Chase my cursor", variable=self.chase)
        self.menu.add_checkbutton(label="Show clock", variable=self.clock)
        self.menu.add_command(label="Start 25 min focus timer", command=lambda: app.parts[0]._focus())
        self.menu.add_command(label="Stop timer",
                              command=lambda: setattr(app.parts[0], "focus_end", 0))
        self.menu.add_separator()
        for label, value in (("Eye + cat", "both"), ("Eye only", "eye"), ("Cat only", "cat")):
            self.menu.add_radiobutton(label=label, value=value, variable=app.mode,
                                      command=app.show)
        for i, m in enumerate(screens(root)):
            self.menu.add_radiobutton(label=f"Home: screen {i + 1} ({m[2] - m[0]}x{m[3] - m[1]})",
                                      value=i, variable=app.screen, command=app.dock)
        self.menu.add_command(label="Back home", command=app.dock)
        self.menu.add_checkbutton(label="Start with Windows", variable=app.auto,
                                  command=lambda: autostart(app.auto.get()))
        self.menu.add_command(label="Quit", command=app.root.destroy)

        c = self.canvas
        c.bind("<ButtonPress-1>", self._press)
        c.bind("<B1-Motion>", self._move)
        c.bind("<ButtonRelease-1>", self._release)
        for event in ("<Button-3>", "<Control-Button-1>"):
            c.bind(event, self._popup)
        if sys.platform == "darwin":
            c.bind("<Button-2>", self._popup)
        c.bind("<Double-Button-1>", self._love, add="+")
        c.bind("<MouseWheel>", lambda e: self._resize(1 if e.delta > 0 else -1))
        c.bind("<Button-4>", lambda e: self._resize(1))
        c.bind("<Button-5>", lambda e: self._resize(-1))
        root.bind("<Escape>", lambda e: app.root.destroy())
        self._tick()

    def _make_transparent(self):
        r = self.root
        r.overrideredirect(True)          # no title bar or border
        r.attributes("-topmost", True)    # stay above other windows
        try:
            if sys.platform == "win32":
                r.attributes("-transparentcolor", KEY)
                return KEY
            if sys.platform == "darwin":
                r.attributes("-transparent", True)
                r.config(bg="systemTransparent")
                return "systemTransparent"
            r.attributes("-alpha", 0.9)   # Linux: see-through dark square
        except tk.TclError:
            pass
        return "black"

    def _color(self, sat=1.0, val=1.0):
        rgb = colorsys.hsv_to_rgb(self.hue, sat, val)
        return "#%02x%02x%02x" % tuple(int(v * 255) for v in rgb)

    def _say(self, text, seconds=2.5):
        self.say_text, self.say_until = text, time.monotonic() + seconds

    def _resize(self, step):
        self.scale = min(1.8, max(0.5, self.scale + step * 0.1))
        size = int(W * self.scale)
        self.canvas.config(width=size, height=int(TALL[self.kind] * self.scale))

    def _focus(self):
        self.focus_end = time.monotonic() + 25 * 60
        self._say("Focus. I am watching.")

    def _love(self, e):
        self._press(e)
        self.love_until = time.monotonic() + 3
        self._say("Aww <3")

    def _burst(self):
        for _ in range(28):
            a, v = random.uniform(0, math.tau), random.uniform(3, 8)
            self.sparks.append([CX, CY, math.cos(a) * v, math.sin(a) * v, 14])

    def _orbit(self, now, front):
        """Comets circling the eye; the back half is drawn behind it."""
        for ring, tilt in enumerate((0.45, -0.45)):
            for comet in range(2):
                for tail in range(9):
                    a = now * (1.6 + ring * 0.5) + comet * math.pi - tail * 0.09
                    if (math.sin(a) > 0) != front:
                        continue
                    x, y = math.cos(a) * 108, math.sin(a) * 34
                    px = CX + x * math.cos(tilt) - y * math.sin(tilt)
                    py = CY + x * math.sin(tilt) + y * math.cos(tilt)
                    r = 4.5 - tail * 0.45
                    self.canvas.create_oval(px - r, py - r, px + r, py + r, outline="",
                                            fill=self._color(1 - 0.7 / (tail + 1),
                                                             1 - tail * 0.08))

    def _cat(self, now, dx, dy, asleep):
        c = self.canvas
        if Image:
            if not hasattr(self, "art"):
                self.art = cat_art()
            d = math.hypot(dx, dy) or 1
            self.photo = keyed(cat_frame(self.art, now, dx / d * 5, dy / d * 2,
                                         asleep or now % 4.3 < .15, now < self.love_until), self.scale)
            c.create_image(0, TOP["cat"], image=self.photo, anchor="nw")
            if now < self.cat_until:
                item = c.create_text(CX, 234, text=self.cat_text, font=("Segoe UI", -14, "bold"))
                x0, y0, x1, y1 = c.bbox(item)
                c.tag_lower(c.create_rectangle(x0 - 7, y0 - 3, x1 + 7, y1 + 3, fill="white"), item)
            return
        fur, line, pink = "#2b2b36", self._color(), "#ff8fb1"
        angry, love = now < self.angry_until, now < self.love_until
        talking = now < self.cat_until
        y = 292 + math.sin(now * 3) * 1.5           # head center, breathing
        sway = math.sin(now * (9 if angry else 2.5)) * 14
        for color, width in ((line, 15), (fur, 11)):   # tail
            c.create_line(150, 352, 188, 358, 200 + sway / 2, 330, 190 + sway, 305,
                          smooth=True, fill=color, width=width, capstyle="round")
        c.create_oval(76, y + 15, 164, 366, fill=fur, outline=line, width=2)
        for side in (-1, 1):
            tip = y - (22 if angry else 48)
            c.create_polygon(CX + side * 40, y - 8, CX + side * 38, tip,
                             CX + side * 10, y - 27, fill=fur, outline=line, width=2)
            c.create_polygon(CX + side * 33, y - 17, CX + side * 33, tip + 9,
                             CX + side * 18, y - 25, fill=pink, outline="")
        c.create_oval(CX - 43, y - 30, CX + 43, y + 30, fill=fur, outline=line, width=2)

        dist = math.hypot(dx, dy) or 1
        lx, ly = dx / dist * 4, dy / dist * 4
        shut = asleep or (now % 4.3) < 0.15
        for side in (-1, 1):                        # big 0_0 eyes
            x = CX + side * 18
            if shut or love:
                mark = "\u2665" if love else "\u2014"
                c.create_text(x, y - 5, text=mark, fill=pink if love else line,
                              font=("Arial", -20, "bold"))
            else:
                c.create_oval(x - 12, y - 17, x + 12, y + 7, fill="white", outline=line)
                wide = 2 if angry else 7
                c.create_oval(x + lx - wide, y - 12 + ly, x + lx + wide, y + 2 + ly,
                              fill="black", outline="")
                c.create_oval(x + lx - 4, y - 10 + ly, x + lx, y - 6 + ly,
                              fill="white", outline="")
        c.create_polygon(CX - 4, y + 9, CX + 4, y + 9, CX, y + 14, fill=pink)
        c.create_line(CX - 9, y + 18, CX - 4, y + 21, CX, y + 15,
                      CX + 4, y + 21, CX + 9, y + 18, fill="white", smooth=True)
        for side in (-1, 1):                        # whiskers
            for k in (-1, 0, 1):
                c.create_line(CX + side * 24, y + 12 + k * 3, CX + side * 58,
                              y + 10 + k * 9, fill="#cfcfd8")
        wave = math.sin(now * 10) * 9 if talking else 0
        paws = [(100, 357), (58 + wave, y + 14) if talking else (140, 357)]
        for x, py in paws:
            c.create_oval(x - 12, py - 9, x + 12, py + 9, fill=fur, outline=line, width=2)

        if talking:                                 # speech bubble
            c.create_polygon(112, 252, 124, 252, 120, 264, fill="white")
            item = c.create_text(CX, 242, text=self.cat_text, fill="black",
                                 font=("Courier New", -15, "bold"))
            x0, y0, x1, y1 = c.bbox(item)
            plate = c.create_rectangle(x0 - 8, y0 - 4, x1 + 8, y1 + 4,
                                       fill="white", outline=line, width=2)
            c.tag_lower(plate, item)

    def _press(self, e):
        self.canvas.focus_force()
        self.drag = (e.x_root, e.y_root, self.x, self.y, False)
        self.on_cat = self.kind == "cat"

    def _move(self, e):
        if not self.drag:
            return
        sx, sy, ox, oy, moved = self.drag
        dx, dy = e.x_root - sx, e.y_root - sy
        self.x = self.tx = ox + dx
        self.y = self.ty = oy + dy
        self.docked = False
        self.drag = (sx, sy, ox, oy, moved or abs(dx) + abs(dy) > 5)

    def _release(self, _e):
        if self.drag and not self.drag[4]:
            now = time.monotonic()
            if self.on_cat:
                self.cat_text, self.cat_until = random.choice(MEOWS), now + 2.5
                self.drag = None
                return
            self.clicks = [t for t in self.clicks if now - t < 2] + [now]
            if len(self.clicks) >= 5:
                self.angry_until, self.love_until = now + 4, 0
                self._say("STOP POKING ME!", 4)
            elif now > self.love_until:
                self._say(random.choice(LINES))
            self.blink_at = now
            self._burst()
        self.drag = None
        self.next_trip = time.monotonic() + 8

    def _popup(self, e):
        self.drag = None
        self.menu.tk_popup(e.x_root, e.y_root)

    def _lid(self, w, h, openness):
        top, bottom = [], []
        for i in range(21):
            n = i / 10 - 1
            y = h * openness * (1 - n * n) ** 0.8
            top += [CX + n * w, CY - y]
            bottom = [CX + n * w, CY + y] + bottom
        return top + bottom

    def _eye(self, now, px, py, bob, size, asleep):
        c = self.canvas
        angry = now < self.angry_until
        if Image:
            if getattr(self, "hue_done", None) != self.hue:
                self.iris, self.hue_done = iris_art(self.hue), self.hue
                self.ball = ball_art()
            if now > self.next_blink:
                self.blink_at, self.next_blink = now, now + random.uniform(2, 6)
            phase = (now - self.blink_at) / 0.3
            o = .03 if asleep else max(.03, abs(2 * phase - 1) if 0 <= phase <= 1 else 1)
            dx, dy = px - (self.x + size / 2), py - (self.y + bob + CY * self.scale)
            d = math.hypot(dx, dy) or 1
            look = min(d / 12, 1)
            pupil = 22 if now < self.love_until else 11 + 8 * max(0, 1 - d / 350)
            self.photo = keyed(eye_art(self.ball, self.iris, o, dx / d * 30 * look,
                                       dy / d * 13 * look, pupil, angry), self.scale)
            c.create_image(0, 0, image=self.photo, anchor="nw")
            info = ""
            if self.focus_end:
                left = int(self.focus_end - now)
                info = f"{left // 60:02d}:{left % 60:02d}"
            elif self.clock.get():
                info = time.strftime("%H:%M:%S")
            for y, text in ((212, info), (24, self.say_text if now < self.say_until else "")):
                if text:
                    item = c.create_text(CX, y, text=text, fill="white", font=("Segoe UI", -15, "bold"))
                    x0, y0, x1, y1 = c.bbox(item)
                    c.tag_lower(c.create_rectangle(x0 - 6, y0 - 3, x1 + 6, y1 + 3, fill="black"), item)
            return
        if self.rain.get():
            for d in self.drops:
                d[1] = (d[1] + d[2]) % H
                for i in range(4):
                    y = d[1] - i * 14
                    if y > 0:
                        c.create_text(d[0], y, text=chr(random.randint(33, 126)),
                                      fill=self._color(val=1 - i * 0.22),
                                      font=("Courier New", -13, "bold"))

        self._orbit(now, False)
        for n in range(48):                       # pulsing energy aura
            a = n * math.tau / 48 + now * 0.2
            r = 100 + 9 * math.sin(now * 4 + n * 1.7)
            c.create_line(CX + math.cos(a) * 94, CY + math.sin(a) * 66,
                          CX + math.cos(a) * r, CY + math.sin(a) * r * 0.72,
                          fill=self._color(val=0.7), width=2)

        if now > self.next_blink:
            self.blink_at = now
            self.next_blink = now + random.uniform(2, 6)
        phase = (now - self.blink_at) / 0.3
        openness = abs(2 * phase - 1) if 0 <= phase <= 1 else 1
        asleep = now - self.last_move > 20 and not self.drag
        openness = 0.05 if asleep else max(0.05, openness)

        dx = px - (self.x + size / 2)
        dy = py - (self.y + bob + CY * self.scale)
        dist = math.hypot(dx, dy) or 1
        reach = min(dist, 22)
        ix, iy = CX + dx / dist * reach, CY + dy / dist * reach * 0.5 * openness

        for w, h, val, width in ((100, 62, 0.25, 7), (95, 57, 0.45, 5),
                                 (90, 53, 0.75, 3)):
            c.create_polygon(self._lid(w, h, openness), smooth=True, fill="",
                             outline=self._color(val=val), width=width)
        for n in range(6):                        # soft 3D shading
            k = n / 5
            c.create_polygon(self._lid(86 - n * 6, 49 - n * 4, openness), smooth=True,
                             fill=self._color(0.28 * (1 - k), 0.7 + 0.3 * k))
        c.create_polygon(self._lid(86, 49, openness), smooth=True, fill="",
                         outline=self._color(), width=3)
        for side in (-1, 1):                      # veins
            for k in (-1, 0, 1):
                x, y = CX + side * 80, CY + k * 9 * openness
                c.create_line(x, y, x - side * 14, y + k * 3 * openness,
                              x - side * 26, y - 3 * openness, smooth=True,
                              width=2 if angry else 1,
                              fill="#d0203a" if angry else "#d99aa5")
        if openness > 0.3:
            r = 28
            pr = 9 + 8 * max(0, 1 - dist / 350)   # pupil grows when you're near
            for n in range(10):
                q = r * (1 - n * 0.065)
                c.create_oval(ix - q, iy - q * openness, ix + q, iy + q * openness,
                              outline="", fill=self._color(
                                  1 - n * 0.05, 0.2 + 0.8 * math.sin(n / 9 * 2.4)))
            for n in range(18):
                a = n * math.tau / 18 + now * 0.5
                c.create_line(ix + math.cos(a) * pr, iy + math.sin(a) * pr * openness,
                              ix + math.cos(a) * 25,
                              iy + math.sin(a) * 25 * openness,
                              fill=self._color(sat=0.6))
            if now < self.love_until:             # heart pupil
                heart = []
                for n in range(30):
                    t = n * math.tau / 30
                    heart += [ix + 16 * math.sin(t) ** 3,
                              iy - (13 * math.cos(t) - 5 * math.cos(2 * t)
                                    - 2 * math.cos(3 * t) - math.cos(4 * t)) * openness]
                c.create_polygon(heart, fill="#ff2d75", outline="black")
            else:                                 # slit pupil when angry
                wide = 4 if angry else pr
                c.create_oval(ix - wide, iy - pr * 1.1 * openness,
                              ix + wide, iy + pr * 1.1 * openness,
                              fill="black", outline="")
            c.create_oval(ix + 7, iy + 6, ix + 11, iy + 10, fill="white", outline="")
            c.create_oval(ix - 14, iy - 14, ix - 5, iy - 5, fill="white", outline="")

        self._orbit(now, True)
        for p in self.sparks:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1
            c.create_line(p[0], p[1], p[0] - p[2] * 2, p[1] - p[3] * 2,
                          fill=self._color(0.4), width=2)
        self.sparks = [p for p in self.sparks if p[4] > 0]

        info = ""
        if self.focus_end:
            left = int(self.focus_end - now)
            info = f"{left // 60:02d}:{left % 60:02d}"
            c.create_arc(CX - 114, CY - 114, CX + 114, CY + 114, start=90,
                         extent=359.9 * left / 1500, style="arc",
                         outline=self._color(), width=4)
        elif self.clock.get():
            info = time.strftime("%H:%M:%S")
        if info:
            c.create_rectangle(CX - 42, 200, CX + 42, 222,
                               fill="black", outline=self._color())
            c.create_text(CX, 211, text=info, fill=self._color(0.3),
                          font=("Courier New", -15, "bold"))

        text = self.say_text if now < self.say_until else "z Z z" if asleep else ""
        if text:
            item = c.create_text(CX, 28, text=text, fill=self._color(),
                                 font=("Courier New", -15, "bold"))
            x0, y0, x1, y1 = c.bbox(item)
            plate = c.create_rectangle(x0 - 6, y0 - 4, x1 + 6, y1 + 4,
                                       fill="black", outline=self._color())
            c.tag_lower(plate, item)

    def _tick(self):
        now = time.monotonic()
        px, py = self.root.winfo_pointerx(), self.root.winfo_pointery()
        if (px, py) != self.pointer:
            self.pointer, self.last_move = (px, py), now

        angry = now < self.angry_until
        theme_hue = self.hue
        if angry:
            self.hue = 0.0
        if self.focus_end and now > self.focus_end:
            self.focus_end = 0
            self._say("Done! Take a break.", 8)
            self._burst()

        size, tall = W * self.scale, TALL[self.kind] * self.scale
        mons = screens(self.root) if now > getattr(self, "scan", 0) else self.mons
        if now > getattr(self, "scan", 0):
            self.mons, self.scan = mons, now + 3   # notice plugged/unplugged screens
        ease = 0.03
        if self.chase.get() and self.kind == "cat" and not self.drag:
            self.tx, self.ty, ease = px + 30, py + 30, 0.09
        elif self.wander.get() and not self.drag:
            if now > self.next_trip:
                l, t, r, b = random.choice(mons)
                self.tx = random.randint(l, int(max(l, r - size)))
                # cat stays on the floor, eye floats in the upper part
                self.ty = b - tall if self.kind == "cat" else random.randint(t, t + (b - t) // 3)
                self.next_trip = now + random.uniform(7, 14)
        elif self.docked and not self.drag:
            l, t, r, b = mons[min(self.app.screen.get(), len(mons) - 1)]
            self.tx = (l + r - size) / 2
            self.ty, ease = (t if self.kind == "eye" else b - tall), 0.1
        if not self.drag:
            self.x += (self.tx - self.x) * ease
            self.y += (self.ty - self.y) * ease
        moving = math.hypot(self.tx - self.x, self.ty - self.y) > 20
        if self.drag:
            bob = 0
        elif self.kind == "cat":
            bob = -abs(math.sin(now * 9)) * 18 if moving else 0   # hops
        else:
            bob = math.sin(now * 2) * 5 + 5
        shake = random.randint(-5, 5) if angry else 0
        self.root.geometry(f"{int(size)}x{int(tall)}+"
                           f"{int(self.x) + shake}+{int(self.y + bob)}")

        c = self.canvas
        c.delete("all")
        asleep = now - self.last_move > 20 and not self.drag
        dx = px - (self.x + size / 2)
        if self.kind == "eye":
            self._eye(now, px, py, bob, size, asleep)
        else:
            self._cat(now, dx, py - (self.y + bob + 68 * self.scale), asleep)
            c.move("all", 0, -TOP["cat"])
        c.scale("all", 0, 0, self.scale, self.scale)
        self.hue = theme_hue
        self.root.after(33, self._tick)


if __name__ == "__main__":
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)   # correct spots on both screens
        except (AttributeError, OSError):
            pass
    window = tk.Tk()
    window.withdraw()
    App(window)
    window.mainloop()
