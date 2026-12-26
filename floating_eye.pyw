"""A Matrix eye that floats on your desktop. Standard library only.

Drag = move, click = talk, right-click = menu, Esc = quit.
"""

import colorsys
import math
import random
import sys
import time
import tkinter as tk

W, H = 240, 240
CX, CY = W // 2, H // 2
KEY = "#010203"   # this exact color turns invisible on Windows
THEMES = {"Matrix": 0.33, "Blood": 0.0, "Ice": 0.55, "Gold": 0.12, "Purple": 0.77}
LINES = ["I can see you.", "Wake up...", "Get back to work.", "Drink some water.",
         "There is no spoon.", "Nice cursor.", "Follow the white rabbit."]


class FloatingEye:
    def __init__(self, root):
        self.root = root
        bg = self._make_transparent()
        self.canvas = tk.Canvas(root, width=W, height=H, bg=bg, highlightthickness=0)
        self.canvas.pack()

        self.hue = THEMES["Matrix"]
        self.wander = tk.BooleanVar(value=True)
        self.rain = tk.BooleanVar(value=True)
        self.x = self.tx = root.winfo_screenwidth() - W - 60
        self.y = self.ty = 80
        self.drag = None
        self.say_text, self.say_until = "", 0
        now = time.monotonic()
        self.next_blink, self.blink_at = now + 2, 0
        self.next_trip, self.last_move = now + 8, now
        self.pointer = (0, 0)
        self.drops = [[x, random.uniform(0, H), random.uniform(1.5, 4)]
                      for x in range(30, W - 20, 20)]

        self.menu = tk.Menu(root, tearoff=0)
        for name, hue in THEMES.items():
            self.menu.add_command(label=name,
                                  command=lambda h=hue: setattr(self, "hue", h))
        self.menu.add_separator()
        self.menu.add_checkbutton(label="Wander around", variable=self.wander)
        self.menu.add_checkbutton(label="Matrix rain", variable=self.rain)
        self.menu.add_command(label="Quit", command=root.destroy)

        c = self.canvas
        c.bind("<ButtonPress-1>", self._press)
        c.bind("<B1-Motion>", self._move)
        c.bind("<ButtonRelease-1>", self._release)
        for event in ("<Button-3>", "<Control-Button-1>"):
            c.bind(event, self._popup)
        if sys.platform == "darwin":
            c.bind("<Button-2>", self._popup)
        root.bind("<Escape>", lambda e: root.destroy())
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

    def _press(self, e):
        self.canvas.focus_force()
        self.drag = (e.x_root, e.y_root, self.x, self.y, False)

    def _move(self, e):
        if not self.drag:
            return
        sx, sy, ox, oy, moved = self.drag
        dx, dy = e.x_root - sx, e.y_root - sy
        self.x = self.tx = ox + dx
        self.y = self.ty = oy + dy
        self.drag = (sx, sy, ox, oy, moved or abs(dx) + abs(dy) > 5)

    def _release(self, _e):
        if self.drag and not self.drag[4]:
            self.say_text = random.choice(LINES)
            self.say_until = time.monotonic() + 2.5
            self.blink_at = time.monotonic()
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

    def _tick(self):
        now = time.monotonic()
        px, py = self.root.winfo_pointerx(), self.root.winfo_pointery()
        if (px, py) != self.pointer:
            self.pointer, self.last_move = (px, py), now

        if self.wander.get() and not self.drag:
            if now > self.next_trip:
                self.tx = random.randint(0, max(1, self.root.winfo_screenwidth() - W))
                self.ty = random.randint(0, max(1, self.root.winfo_screenheight() - H - 60))
                self.next_trip = now + random.uniform(8, 16)
            self.x += (self.tx - self.x) * 0.02
            self.y += (self.ty - self.y) * 0.02
        bob = 0 if self.drag else math.sin(now * 2) * 8
        self.root.geometry(f"{W}x{H}+{int(self.x)}+{int(self.y + bob)}")

        c = self.canvas
        c.delete("all")
        if self.rain.get():
            for d in self.drops:
                d[1] = (d[1] + d[2]) % H
                for i in range(4):
                    y = d[1] - i * 14
                    if y > 0:
                        c.create_text(d[0], y, text=chr(random.randint(33, 126)),
                                      fill=self._color(val=1 - i * 0.22),
                                      font=("Courier New", -13, "bold"))

        if now > self.next_blink:
            self.blink_at = now
            self.next_blink = now + random.uniform(2, 6)
        phase = (now - self.blink_at) / 0.3
        openness = abs(2 * phase - 1) if 0 <= phase <= 1 else 1
        asleep = now - self.last_move > 20 and not self.drag
        openness = 0.05 if asleep else max(0.05, openness)

        dx, dy = px - (self.x + CX), py - (self.y + bob + CY)
        dist = math.hypot(dx, dy) or 1
        reach = min(dist, 22)
        ix, iy = CX + dx / dist * reach, CY + dy / dist * reach * 0.5 * openness

        c.create_polygon(self._lid(96, 58, openness), smooth=True, fill="",
                         outline=self._color(val=0.5), width=3)
        c.create_polygon(self._lid(86, 49, openness), smooth=True,
                         fill="#f4fff6", outline=self._color(), width=4)
        if openness > 0.3:
            r = 28
            pr = 9 + 8 * max(0, 1 - dist / 350)   # pupil grows when you're near
            c.create_oval(ix - r, iy - r * openness, ix + r, iy + r * openness,
                          fill=self._color(val=0.6), outline=self._color(val=0.25),
                          width=3)
            for n in range(18):
                a = n * math.tau / 18 + now * 0.5
                c.create_line(ix + math.cos(a) * pr, iy + math.sin(a) * pr * openness,
                              ix + math.cos(a) * 25,
                              iy + math.sin(a) * 25 * openness,
                              fill=self._color(sat=0.6))
            c.create_oval(ix - pr, iy - pr * openness, ix + pr, iy + pr * openness,
                          fill="black", outline="")
            c.create_oval(ix - 14, iy - 14, ix - 5, iy - 5, fill="white", outline="")

        text = self.say_text if now < self.say_until else "z Z z" if asleep else ""
        if text:
            item = c.create_text(CX, 28, text=text, fill=self._color(),
                                 font=("Courier New", -15, "bold"))
            x0, y0, x1, y1 = c.bbox(item)
            plate = c.create_rectangle(x0 - 6, y0 - 4, x1 + 6, y1 + 4,
                                       fill="black", outline=self._color())
            c.tag_lower(plate, item)

        self.root.after(33, self._tick)


if __name__ == "__main__":
    window = tk.Tk()
    FloatingEye(window)
    window.mainloop()
