"""Zane's Christmas snow globe.
Drag = move and shake, click = magic, scroll = resize, right-click = menu, Esc = quit.
Needs Pillow:  py -m pip install pillow
"""
import json, math, os, random, sys, time
import tkinter as tk
from tkinter import messagebox
try:
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
except ImportError:
    tk.Tk().withdraw()
    messagebox.showinfo("Snow globe", "Please run this once:\n\npy -m pip install pillow")
    sys.exit()

W, H, S = 360, 440, 2
KEY = (1, 2, 3)
SAVE = os.path.join(os.path.expanduser("~"), ".snow_globe.json")
RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
WISHES = ["Merry Christmas, Zane!", "Purrr... stay cozy", "Make a wish", "You did great this year",
          "Hot chocolate time?", "Meow-y Christmas!"]


def P(*v):
    return [x * S for x in v]


def layer():
    return Image.new("RGBA", (W * S, H * S))


def oval(d, x, y, rx, ry, fill, **kw):
    d.ellipse(P(x - rx, y - ry, x + rx, y + ry), fill=fill, **kw)


def poly(d, points, fill):
    d.polygon([(x * S, y * S) for x, y in points], fill=fill)


def glow(img, x, y, r, color):
    g = Image.new("RGBA", (r * 4 * S, r * 4 * S))
    ImageDraw.Draw(g).ellipse((r * S, r * S, r * 3 * S, r * 3 * S), fill=color)
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * S / 2)),
                        (int((x - 2 * r) * S), int((y - 2 * r) * S)))


def scenery():
    rnd = random.Random(4)
    img = layer()
    d = ImageDraw.Draw(img)
    for y in range(0, 370):                                   # night sky
        k = y / 370
        d.rectangle(P(0, y, W, y + 1), fill=(int(18 + 60 * k), int(22 + 55 * k), int(58 + 80 * k), 255))
    for _ in range(70):
        oval(d, rnd.uniform(20, 340), rnd.uniform(20, 200), .8, .8, (255, 245, 220, rnd.randint(90, 230)))
    glow(img, 95, 90, 34, (255, 236, 190, 120))
    d = ImageDraw.Draw(img)
    oval(d, 180, 385, 260, 120, (170, 190, 232, 255))          # hills
    oval(d, 80, 420, 220, 135, (214, 226, 250, 255))
    oval(d, 270, 430, 210, 130, (238, 244, 255, 255))
    d.rectangle(P(239, 280, 253, 310), fill=(105, 70, 55, 255))
    for top, bottom, half, shade in ((195, 292, 62, 0), (162, 248, 50, 12), (132, 204, 36, 24)):
        pts = [(246, top), (246 + half, bottom)]
        pts += [(246 + half - i * half / 3, bottom + (10 if i % 2 else 0)) for i in range(1, 6)]
        poly(d, pts + [(246 - half, bottom)], (30 + shade, 96 + shade, 86 + shade, 255))
    return img


def star(d, x, y, r, fill):
    poly(d, [(x + math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .45),
              y - math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .45)) for i in range(10)], fill)


def moon(d, gx, gy, shut):
    oval(d, 95, 90, 32, 32, (255, 240, 200, 255))
    if shut:
        d.arc(P(78, 76, 112, 100), 20, 160, fill=(90, 70, 100, 255), width=3 * S)
    else:
        oval(d, 95, 90, 18, 18, (255, 255, 255, 255))
        oval(d, 95 + gx * 6, 90 + gy * 6, 10, 10, (92, 130, 200, 255))
        oval(d, 95 + gx * 7, 90 + gy * 7, 5, 5, (30, 28, 55, 255))
        oval(d, 92 + gx * 6, 86 + gy * 6, 3, 3, (255, 255, 255, 255))
    for x in (74, 116):
        oval(d, x, 102, 5, 3, (255, 170, 160, 170))


def cat(d, t, gx, gy, shut):
    fur, light, ink = (238, 168, 105, 255), (255, 236, 214, 255), (75, 48, 55, 255)
    tail = [(138 + 40 * u, 322 - 34 * u * u + math.sin(t * 1.8 + u * 3) * 5 * u) for u in (i / 20 for i in range(21))]
    for x, y in tail:
        oval(d, x, y, 9, 9, fur)
    oval(d, 115, 303, 36, 33, fur)
    oval(d, 115, 312, 20, 22, light)
    for x in (100, 130):
        oval(d, x, 333, 12, 8, light)
    for s in (-1, 1):
        poly(d, [(115 + s * 36, 253), (115 + s * 32, 212), (115 + s * 8, 232)], fur)
        poly(d, [(115 + s * 30, 242), (115 + s * 28, 222), (115 + s * 15, 233)], (255, 160, 165, 255))
    oval(d, 115, 258, 40, 32, fur)
    oval(d, 115, 272, 19, 13, light)
    for s in (-1, 1):
        x = 115 + s * 17
        if shut:
            d.arc(P(x - 9, 250, x + 9, 264), 20, 160, fill=ink, width=3 * S)
        else:
            oval(d, x, 258, 9, 10, ink)
            oval(d, x - 3 + gx * 2, 254 + gy * 2, 3.5, 3.5, (255, 255, 255, 255))
        oval(d, 115 + s * 29, 271, 6, 4, (255, 130, 140, 140))
        for k in (-1, 1):
            d.line(P(115 + s * 24, 272 + k * 3, 115 + s * 52, 270 + k * 8), fill=(255, 250, 240, 220), width=S)
    poly(d, [(111, 266), (119, 266), (115, 271)], (225, 100, 115, 255))
    d.arc(P(107, 267, 115, 278), 20, 160, fill=ink, width=S)
    d.arc(P(115, 267, 123, 278), 20, 160, fill=ink, width=S)
    poly(d, [(86, 236), (110, 196), (152, 214), (140, 236)], (214, 62, 78, 255))      # santa hat
    d.rounded_rectangle(P(82, 229, 146, 241), radius=6 * S, fill=(255, 250, 245, 255))
    oval(d, 153, 216 + math.sin(t * 2) * 2, 9, 9, (255, 250, 245, 255))
    d.rounded_rectangle(P(92, 286, 138, 294), radius=4 * S, fill=(214, 62, 78, 255))  # scarf
    d.rounded_rectangle(P(124, 290, 135, 312), radius=4 * S, fill=(190, 48, 66, 255))


def base():
    img = layer()
    d = ImageDraw.Draw(img)
    poly(d, [(72, 340), (288, 340), (318, 420), (42, 420)], (128, 46, 58, 255))
    d.rounded_rectangle(P(38, 408, 322, 432), radius=12 * S, fill=(96, 32, 46, 255))
    d.rounded_rectangle(P(70, 338, 290, 356), radius=9 * S, fill=(232, 190, 108, 255))
    d.rounded_rectangle(P(88, 370, 272, 399), radius=8 * S, fill=(245, 214, 140, 255))
    return img


class Globe:
    def __init__(self, root):
        self.root = root
        try:
            with open(SAVE) as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {}
        self.auto = tk.BooleanVar(value=self.data.get("auto", True))
        self.autostart()
        self.scale = self.data.get("scale", 1.0)
        self.scene, self.stand = scenery(), base()
        self.mask = layer().getchannel("A")
        ImageDraw.Draw(self.mask).ellipse(P(12, 8, 348, 362), fill=255)
        self.snow = [[random.uniform(12, 348), random.uniform(0, 360), random.uniform(.8, 2.8),
                      random.uniform(0, 6)] for _ in range(130)]
        self.wind = self.wish_until = 0
        self.wish, self.drag, self.sparks = "", None, []
        x = self.data.get("x", (root.winfo_screenwidth() - W) // 2)
        self.x, self.y = x, self.data.get("y", 20)
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        if sys.platform == "win32":
            root.attributes("-transparentcolor", "#010203")
        self.label = tk.Label(root, bd=0, bg="#010203")
        self.label.pack()
        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_checkbutton(label="Start when PC turns on", variable=self.auto, command=self.autostart)
        self.menu.add_command(label="Quit", command=self.quit)
        self.label.bind("<ButtonPress-1>", self.press)
        self.label.bind("<B1-Motion>", self.move)
        self.label.bind("<ButtonRelease-1>", self.release)
        self.label.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))
        self.label.bind("<MouseWheel>", self.resize)
        root.bind("<Escape>", lambda e: self.quit())
        self.place()
        self.tick()

    def save(self):
        self.data.update(x=int(self.x), y=int(self.y), scale=self.scale, auto=self.auto.get())
        try:
            with open(SAVE, "w") as f:
                json.dump(self.data, f)
        except OSError:
            pass

    def autostart(self):
        if sys.platform != "win32":
            return
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN, 0, winreg.KEY_SET_VALUE) as k:
                if self.auto.get():
                    exe = sys.executable.replace("python.exe", "pythonw.exe")
                    winreg.SetValueEx(k, "SnowGlobe", 0, winreg.REG_SZ,
                                      f'"{exe}" "{os.path.abspath(__file__)}"')
                else:
                    winreg.DeleteValue(k, "SnowGlobe")
        except OSError:
            pass

    def place(self):
        self.root.geometry(f"{int(W * self.scale)}x{int(H * self.scale)}+{int(self.x)}+{int(self.y)}")

    def press(self, e):
        self.drag = (e.x_root, e.y_root, False)

    def move(self, e):
        if self.drag:
            dx, dy = e.x_root - self.drag[0], e.y_root - self.drag[1]
            self.x, self.y = self.x + dx, self.y + dy
            self.wind = max(-9, min(9, self.wind - dx * .12))
            self.drag = (e.x_root, e.y_root, self.drag[2] or abs(dx) + abs(dy) > 2)
            self.place()

    def release(self, e):
        if self.drag and not self.drag[2]:
            self.wish, self.wish_until = random.choice(WISHES), time.time() + 3
            self.sparks = [[180, 130, math.cos(i) * random.uniform(2, 6), math.sin(i) * random.uniform(2, 6), 30]
                           for i in range(36)]
        self.drag = None
        self.save()

    def resize(self, e):
        self.scale = round(min(1.8, max(.6, self.scale + (.1 if e.delta > 0 else -.1))), 1)
        self.place()
        self.save()

    def quit(self):
        self.save()
        self.root.destroy()

    def frame(self, t, gx, gy):
        world = self.scene.copy()
        d = ImageDraw.Draw(world)
        moon(d, gx, gy, t % 7 < .2)
        colors = ((255, 196, 90), (255, 110, 130), (130, 200, 255), (190, 255, 170))
        spots = ((230, 184), (262, 196), (218, 232), (248, 226), (282, 238), (206, 278), (238, 268),
                 (272, 274), (295, 286), (246, 158))
        for i, (x, y) in enumerate(spots):
            c = colors[i % 4]
            a = int(110 + 100 * math.sin(t * 1.7 + i * 2))
            glow(world, x, y, 7, c + (max(20, a),))
            d = ImageDraw.Draw(world)
            oval(d, x, y, 3.5, 3.5, c + (255,))
        glow(world, 246, 130, 14, (255, 220, 120, int(150 + 80 * math.sin(t * 2))))
        d = ImageDraw.Draw(world)
        star(d, 246, 130, 14, (255, 226, 130, 255))
        cat(d, t, gx, gy, t % 4.5 < .18)
        flakes = layer()
        f = ImageDraw.Draw(flakes)
        for p in self.snow:
            p[0] = 12 + (p[0] - 12 + math.sin(t + p[3]) * .3 + self.wind * p[2] / 2) % 336
            p[1] = (p[1] + p[2] * .45 + abs(self.wind) * math.sin(t * 9 + p[3])) % 360
            oval(f, p[0], p[1], p[2], p[2], (255, 255, 255, 215))
        for p in self.sparks:
            p[0], p[1], p[4] = p[0] + p[2], p[1] + p[3], p[4] - 1
            star(f, p[0], p[1], 6 * p[4] / 30 + 1, (255, 224, 140, 255))
        self.sparks = [p for p in self.sparks if p[4] > 0]
        self.wind *= .95
        world.putalpha(255)
        world.alpha_composite(flakes)
        img = layer()
        img.paste(world, (0, 0), self.mask)
        d = ImageDraw.Draw(img)                                   # glass rim and shine
        d.ellipse(P(12, 8, 348, 362), outline=(200, 225, 255, 255), width=3 * S)
        d.arc(P(30, 26, 330, 344), 195, 250, fill=(235, 245, 255, 255), width=5 * S)
        d.arc(P(30, 26, 330, 344), 260, 268, fill=(235, 245, 255, 255), width=5 * S)
        img.alpha_composite(self.stand)
        return img.reduce(S)

    def tick(self):
        start, t = time.time(), time.time()
        cx, cy = self.x + W * self.scale / 2, self.y + 220 * self.scale
        dx, dy = self.root.winfo_pointerx() - cx, self.root.winfo_pointery() - cy
        far = max(250, math.hypot(dx, dy))
        img = self.frame(t, dx / far, dy / far)
        text = self.wish if t < self.wish_until else "Merry Christmas, Zane"
        ImageDraw.Draw(img).text((180, 385), text, fill=(110, 40, 52, 255), anchor="mm", font=FONT)
        if self.scale != 1:
            img = img.resize((int(W * self.scale), int(H * self.scale)), Image.LANCZOS)
        flat = Image.new("RGB", img.size, KEY)
        flat.paste(img, (0, 0), img.getchannel("A").point(lambda a: 255 if a > 127 else 0))
        self.photo = ImageTk.PhotoImage(flat)
        self.label.config(image=self.photo)
        self.root.after(max(10, 45 - int((time.time() - start) * 1000)), self.tick)


def load_font():
    for name in ("georgiai.ttf", "segoeui.ttf", "DejaVuSerif-Italic.ttf"):
        try:
            from PIL import ImageFont
            return ImageFont.truetype(name, 15)
        except OSError:
            pass
    return ImageFont.load_default()


FONT = load_font()

if __name__ == "__main__":
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            pass
    window = tk.Tk()
    Globe(window)
    window.mainloop()
