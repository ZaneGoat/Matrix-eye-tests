#!/usr/bin/env python3
"""MATRIX EYE ULTRA. Run: python3 matrix_eye_ultra.py  (standard library only)."""

import colorsys
import math
import random
import time
import tkinter as tk

FONT = ("Courier New", -15, "bold")
CELL_W, CELL_H = 11, 17
LEVELS = 18              # brightness steps in a rain trail
SLEEP_AFTER = 8.0        # seconds without mouse movement
THEMES = [("Matrix", 0.33), ("Blood", 0.0), ("Ice", 0.55),
          ("Gold", 0.12), ("Rainbow", None)]
MESSAGES = ["Wake up...", "The Matrix has you.", "Follow the white rabbit.",
            "I can see you.", "There is no spoon."]


def color(hue, sat, val):
    r, g, b = colorsys.hsv_to_rgb(hue % 1, sat, val)
    return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


def make_ramp(hue):
    """Colors from almost black (0) to almost white (LEVELS)."""
    ramp = [color(hue, 1, 0.12 + 0.88 * i / LEVELS) for i in range(LEVELS)]
    return ramp + [color(hue, 0.15, 1)]


def rand_char():
    return chr(random.randint(33, 126))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def make_icon(size=64):
    """Draw the window icon pixel by pixel, so no image file is needed."""
    img = tk.PhotoImage(width=size, height=size)
    img.put("#000000", to=(0, 0, size, size))
    mid = size / 2
    for y in range(size):
        for x in range(size):
            nx, ny = (x - mid) / (mid - 2), (y - mid) / (mid * 0.6)
            if abs(ny) <= 1 - nx * nx:
                d = math.hypot(x - mid, y - mid)
                c = "#000000" if d < 6 else "#2ecc71" if d < 14 else "#e8ffe8"
                img.put(c, (x, y))
    return img


class App:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.theme = 0
        self.ramps = {}
        self.awake = False
        self.warp = self.glitch = self.firing = self.fullscreen = False
        self.show_help = True
        self.started = self.last_move = time.monotonic()
        self.pointer = (0, 0)
        self.look = [0.0, 0.0]
        self.next_blink = 0.0
        self.blink_at = -10.0
        self.particles, self.waves = [], []
        self.size = (900, 650)
        self.resize_job = None
        self._build_eye()
        self._reset_rain()

        c = self.canvas
        c.bind("<Configure>", self._on_resize)
        c.bind("<ButtonPress-1>", self._press)
        c.bind("<ButtonRelease-1>", lambda e: setattr(self, "firing", False))
        c.bind("<ButtonPress-3>", self._shockwave)
        c.bind("<ButtonPress-2>", self._shockwave)   # macOS right click
        root.bind("<Key>", self._key)
        self._tick()

    # ---------- setup ----------
    def _on_resize(self, event):
        self.size = (event.width, event.height)
        if self.resize_job:
            self.root.after_cancel(self.resize_job)
        self.resize_job = self.root.after(150, self._reset_rain)

    def _reset_rain(self):
        self.resize_job = None
        self.canvas.delete("rain")
        w, h = self.size
        self.cols, self.rows = w // CELL_W + 1, h // CELL_H + 1
        self.cells, self.lit = {}, {}
        self.drops = [self._new_drop(col) for col in range(self.cols)]

    def _new_drop(self, col):
        return {"col": col, "y": random.uniform(-self.rows * 1.5, 0),
                "speed": random.uniform(0.25, 0.85)}

    def _build_eye(self):
        c = self.canvas
        self.glow = [c.create_polygon(0, 0, 0, 0, 0, 0, fill="", smooth=True)
                     for _ in range(3)]
        self.sclera = c.create_polygon(0, 0, 0, 0, 0, 0, smooth=True, width=3)
        self.iris = c.create_oval(0, 0, 0, 0, width=3)
        self.spokes = [c.create_line(0, 0, 0, 0) for _ in range(24)]
        self.pupil = c.create_oval(0, 0, 0, 0, fill="black", outline="")
        self.shine = c.create_oval(0, 0, 0, 0, fill="white", outline="")

    # ---------- input ----------
    def _wake(self):
        now = time.monotonic()
        self.awake = True
        self.started = self.last_move = now
        self.next_blink = now + 2.3

    def _press(self, _event):
        if not self.awake:
            self._wake()
        else:
            self.firing = True
            self.last_move = time.monotonic()

    def _shockwave(self, event):
        if self.awake:
            self.waves.append([event.x, event.y, 5])
            self.last_move = time.monotonic()

    def _key(self, event):
        k = event.keysym.lower()
        if k in ("return", "space") and not self.awake:
            self._wake()
        elif k == "space":
            self.warp = not self.warp
        elif k == "t":
            self.theme = (self.theme + 1) % len(THEMES)
        elif k == "g":
            self.glitch = not self.glitch
        elif k == "h":
            self.show_help = not self.show_help
        elif k == "r":
            self.awake = self.firing = False
        elif k in ("f", "f11"):
            self.fullscreen = not self.fullscreen
            self.root.attributes("-fullscreen", self.fullscreen)
        elif k == "escape":
            self.root.destroy()

    # ---------- drawing ----------
    def _ramp(self, col=0):
        hue = THEMES[self.theme][1]
        if hue is None:
            hue = (col // 4 % 12) / 12
        if hue not in self.ramps:
            self.ramps[hue] = make_ramp(hue)
        return self.ramps[hue]

    def _light(self, col, row, level):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        key = (col, row)
        if key not in self.cells:
            self.cells[key] = self.canvas.create_text(
                col * CELL_W + 5, row * CELL_H + 8, font=FONT, tags="rain")
            self.canvas.tag_lower(self.cells[key])
        self.lit[key] = level
        self.canvas.itemconfig(self.cells[key], text=rand_char(),
                               fill=self._ramp(col)[level])

    def _rain(self):
        for key, level in list(self.lit.items()):
            level -= 1
            if level < 0:
                del self.lit[key]
                self.canvas.itemconfig(self.cells[key], text="")
            else:
                self.lit[key] = level
                self.canvas.itemconfig(self.cells[key],
                                       fill=self._ramp(key[0])[level])
        boost = 2.8 if self.warp else 1
        for i, d in enumerate(self.drops):
            old = int(d["y"])
            d["y"] += d["speed"] * boost
            for row in range(old + 1, int(d["y"]) + 1):
                self._light(d["col"], row, LEVELS)
            if d["y"] > self.rows + 4:
                self.drops[i] = self._new_drop(d["col"])

    def _lid(self, cx, cy, w, h, openness):
        top, bottom = [], []
        for i in range(21):
            n = i / 10 - 1
            y = h * openness * (1 - n * n) ** 0.8
            top += [cx + n * w, cy - y]
            bottom = [cx + n * w, cy + y] + bottom
        return top + bottom

    def _eye(self, now):
        c = self.canvas
        W, H = self.size
        ramp = self._ramp(int(now * 8))
        t = now - self.started
        rise = clamp(t / 2)
        rise = rise * rise * (3 - 2 * rise)
        w = min(190, W * 0.3)
        h = w * 0.55
        cx = W / 2
        cy = (H + h + 40) * (1 - rise) + H * 0.46 * rise
        px, py = self.pointer
        asleep = now - self.last_move > SLEEP_AFTER and not self.firing

        if now >= self.next_blink:
            self.blink_at = now
            double = self.next_blink - self.started < 2.4
            self.next_blink = now + (0.6 if double else random.uniform(2.5, 6))
        phase = (now - self.blink_at) / 0.3
        openness = abs(2 * phase - 1) if 0 <= phase <= 1 else 1
        openness = 0.04 if asleep else max(0.04, openness)

        dx, dy = (px - cx, py - cy) if t > 2 else (0, 0)
        dist = math.hypot(dx, dy)
        if dist > w * 0.22:
            dx, dy = dx * w * 0.22 / dist, dy * w * 0.22 / dist
        self.look[0] += (dx - self.look[0]) * 0.25
        self.look[1] += (dy * 0.55 - self.look[1]) * 0.25
        ix, iy = cx + self.look[0], cy + self.look[1] * openness

        pulse = 1 + 0.03 * math.sin(now * 3)
        for n, item in enumerate(self.glow):
            s = pulse + (3 - n) * 0.09
            c.coords(item, *self._lid(cx, cy, w * s, h * s, openness))
            c.itemconfig(item, outline=ramp[4 + n * 4], width=2)
        c.coords(self.sclera, *self._lid(cx, cy, w, h, openness))
        c.itemconfig(self.sclera, fill="#f4fff6", outline=ramp[14])

        r = h * 0.56
        near = clamp(1 - dist / 300) if t > 2 else 0
        pr = r * (0.3 + 0.3 * near)          # pupil grows when you get close
        c.coords(self.iris, ix - r, iy - r * openness, ix + r, iy + r * openness)
        c.itemconfig(self.iris, fill=ramp[9], outline=ramp[4])
        for n, line in enumerate(self.spokes):
            a = n * math.tau / 24 + now * (2.5 if self.firing else 0.3)
            c.coords(line, ix + math.cos(a) * pr, iy + math.sin(a) * pr * openness,
                     ix + math.cos(a) * r * 0.9,
                     iy + math.sin(a) * r * 0.9 * openness)
            c.itemconfig(line, fill=ramp[15 if n % 2 else 5])
        c.coords(self.pupil, ix - pr, iy - pr * openness, ix + pr, iy + pr * openness)
        c.coords(self.shine, ix - r * 0.45, iy - r * 0.45 * openness,
                 ix - r * 0.18, iy - r * 0.18 * openness)
        state = "hidden" if openness < 0.25 else "normal"
        for item in [self.iris, self.pupil, self.shine, *self.spokes]:
            c.itemconfig(item, state=state)

        if asleep:
            c.create_text(cx + w * 0.7, cy - h - 10 * math.sin(now * 2),
                          text="z Z z", fill=ramp[15],
                          font=("Courier New", 24, "bold"), tags="fx")
        elif self.firing and t > 2:
            self._laser(ix, iy, px, py, ramp)

    def _laser(self, x0, y0, x1, y1, ramp):
        for width, level in ((16, 6), (8, 12), (3, LEVELS)):
            jitter = random.uniform(-3, 3)
            self.canvas.create_line(x0, y0, x1 + jitter, y1 - jitter, tags="fx",
                                    fill=ramp[level], width=width, capstyle="round")
        for _ in range(5):
            a, s = random.uniform(0, math.tau), random.uniform(3, 10)
            self.particles.append([x1, y1, math.cos(a) * s, math.sin(a) * s, LEVELS])
        self._light(int(x1 // CELL_W), int(y1 // CELL_H), LEVELS)

    def _effects(self):
        c = self.canvas
        ramp = self._ramp()
        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.5
            p[4] -= 1
            c.create_line(p[0], p[1], p[0] - p[2], p[1] - p[3],
                          fill=ramp[max(0, p[4])], width=2, tags="fx")
        self.particles = [p for p in self.particles if p[4] > 0]
        for x, y, r in self.waves:
            c.create_oval(x - r, y - r, x + r, y + r, outline=ramp[LEVELS],
                          width=3, tags="fx")
            for _ in range(int(min(90, r / 3))):
                a = random.uniform(0, math.tau)
                self._light(int((x + math.cos(a) * r) // CELL_W),
                            int((y + math.sin(a) * r) // CELL_H), LEVELS)
        self.waves = [[x, y, r + 22] for x, y, r in self.waves
                      if r < max(self.size) * 1.2]
        if self.glitch or random.random() < 0.004:
            for _ in range(random.randint(2, 7)):
                x, y = random.randrange(self.size[0]), random.randrange(self.size[1])
                c.create_rectangle(x, y, x + random.randint(30, 260),
                                   y + random.randint(2, 9), outline="",
                                   fill=random.choice(("#ff0055", "#00ffee", ramp[14])),
                                   stipple="gray50", tags="fx")

    def _text(self, x, y, text, size, fill):
        """Text on a black plate so the rain never makes it unreadable."""
        item = self.canvas.create_text(x, y, text=text, fill=fill, tags="fx",
                                       font=("Courier New", size, "bold"),
                                       justify="center")
        x0, y0, x1, y1 = self.canvas.bbox(item)
        plate = self.canvas.create_rectangle(x0 - 8, y0 - 4, x1 + 8, y1 + 4,
                                             fill="black", outline="", tags="fx")
        self.canvas.tag_lower(plate, item)

    def _start_icon(self, now):
        c = self.canvas
        W, H = self.size
        cx, cy = W / 2, H / 2 - 20
        ramp = self._ramp()
        r = 72 + 5 * math.sin(now * 4)
        c.create_oval(cx - r, cy - r, cx + r, cy + r, fill="black",
                      outline=ramp[14], width=4, tags=("fx", "start"))
        c.create_polygon(*self._lid(cx, cy, 52, 30, 1), smooth=True, width=3,
                         fill="black", outline=ramp[LEVELS], tags="fx")
        c.create_oval(cx - 15, cy - 15, cx + 15, cy + 15, fill=ramp[12],
                      outline="", tags="fx")
        c.create_oval(cx - 6, cy - 6, cx + 6, cy + 6, fill="black", tags="fx")
        self._text(cx, cy + 112, "Click to wake it", 18, ramp[LEVELS])

    def _hud(self, now):
        W, H = self.size
        ramp = self._ramp()
        t = now - self.started
        if t > 2.5:
            n = int((t - 2.5) // 6)
            message = MESSAGES[n % len(MESSAGES)]
            typed = message[:int(((t - 2.5) % 6) * 14)]
            if typed:
                self._text(W / 2, H * 0.8, typed + "_", 18, ramp[LEVELS])
        if self.show_help:
            self._text(W / 2, H - 28,
                       "Hold left: laser   Right: shockwave   Space: warp\n"
                       "T: theme   G: glitch   F: fullscreen   "
                       "H: hide   R: restart", 10, ramp[15])

    # ---------- main loop ----------
    def _tick(self):
        began = time.monotonic()
        pointer = (self.root.winfo_pointerx() - self.canvas.winfo_rootx(),
                   self.root.winfo_pointery() - self.canvas.winfo_rooty())
        if pointer != self.pointer:
            self.pointer, self.last_move = pointer, began
        self.canvas.delete("fx")
        self._rain()
        eye_items = [*self.glow, self.sclera, self.iris, *self.spokes,
                     self.pupil, self.shine]
        if self.awake:
            for item in eye_items:
                self.canvas.itemconfig(item, state="normal")
            self._eye(began)
            self._effects()
            self._hud(began)
        else:
            for item in eye_items:
                self.canvas.itemconfig(item, state="hidden")
            self._start_icon(began)
        spent = int((time.monotonic() - began) * 1000)
        self.root.after(max(1, 33 - spent), self._tick)


def main():
    root = tk.Tk()
    root.title("Matrix Eye Ultra")
    root.geometry("900x650")
    root.minsize(480, 360)
    icon = make_icon()
    root.iconphoto(True, icon)
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
