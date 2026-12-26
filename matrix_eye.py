#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Matrix-style ASCII rain with an animated, cursor-tracking eye.

Run with: python3 matrix_eye.py
Only the Python standard library is used.
"""

import math
import random
import time
import tkinter as tk

ASCII_RANGE = (33, 126)
FONT_FAMILY = "Courier New"
FONT_SIZE = 12
FPS = 30
COLUMN_DENSITY = 0.75
MIN_SPEED = 3
MAX_SPEED = 7
BRIGHT = ("#CCFFCC", "#99FF99", "#66FF66")
DIM = "#003300"


def rand_char():
    return chr(random.randint(*ASCII_RANGE))


class MatrixRain:
    """Draw Matrix-style character rain behind other canvas items."""

    def __init__(self, canvas):
        self.canvas = canvas
        self._resize_job = None
        self._generation = 0
        self.canvas.bind("<Configure>", self._on_resize, add="+")
        self._reset_grid()
        self._last = time.monotonic()
        self._run()

    def _on_resize(self, _event):
        if self._resize_job is not None:
            self.canvas.after_cancel(self._resize_job)
        self._resize_job = self.canvas.after(120, self._reset_grid)

    def _reset_grid(self):
        self._resize_job = None
        self._generation += 1
        self.canvas.delete("matrix_char")
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        self.char_w = FONT_SIZE * 0.6
        self.char_h = FONT_SIZE * 1.2
        self.cols = max(1, int(width // self.char_w))
        self.rows = max(1, int(height // self.char_h))
        self.items = [[None for _ in range(self.rows)] for _ in range(self.cols)]

        for col in range(self.cols):
            for row in range(self.rows):
                x = col * self.char_w + self.char_w / 2
                y = row * self.char_h + self.char_h / 2
                self.items[col][row] = self.canvas.create_text(
                    x, y,
                    text=" ",
                    fill=DIM,
                    font=(FONT_FAMILY, FONT_SIZE),
                    tags=("matrix_char",),
                    anchor="center",
                )

        self.drops = []
        for col in range(self.cols):
            if random.random() < COLUMN_DENSITY:
                self._spawn_drop(col)

    def _spawn_drop(self, col):
        if col >= self.cols:
            return
        self.drops.append({
            "col": col,
            "row": random.randint(-self.rows, 0),
            "speed": random.randint(MIN_SPEED, MAX_SPEED),
            "timer": 0,
            "length": random.randint(8, 20),
        })

    def _run(self):
        now = time.monotonic()
        if now - self._last >= 1 / FPS:
            self._update()
            self._last = now
        self.canvas.after(1, self._run)

    def _update(self):
        for column in self.items:
            for item in column:
                if self.canvas.itemcget(item, "fill") != DIM:
                    self.canvas.itemconfig(item, fill=DIM)

        for drop in list(self.drops):
            drop["timer"] += 1
            if drop["timer"] < drop["speed"]:
                continue
            drop["timer"] = 0
            drop["row"] += 1
            head = drop["row"]
            col = drop["col"]

            if 0 <= head < self.rows:
                self.canvas.itemconfig(
                    self.items[col][head], text=rand_char(), fill=BRIGHT[0]
                )

            for offset, color in enumerate(BRIGHT[1:], start=1):
                row = head - offset
                if 0 <= row < self.rows:
                    self.canvas.itemconfig(
                        self.items[col][row], text=rand_char(), fill=color
                    )

            dim_row = head - len(BRIGHT) - 1
            if 0 <= dim_row < self.rows:
                self.canvas.itemconfig(
                    self.items[col][dim_row], text=rand_char(), fill=DIM
                )

            if drop["row"] - drop["length"] > self.rows:
                self.drops.remove(drop)
                generation = self._generation
                self.canvas.after(
                    random.randint(200, 1200),
                    lambda c=col, g=generation: self._respawn(c, g),
                )

    def _respawn(self, col, generation):
        if generation == self._generation:
            self._spawn_drop(col)


class Eye:
    """An eye that rises, blinks twice, then follows the mouse pointer."""

    RISE_DURATION = 2.0
    BLINK_DURATION = 0.48
    BLINK_STARTS = (0.25, 0.95)

    def __init__(self, canvas):
        self.canvas = canvas
        self.started = time.monotonic()
        self.items = {
            "sclera": canvas.create_oval(0, 0, 0, 0, fill="#F7FFF7",
                                         outline="#99FF99", width=3, tags=("eye",)),
            "iris": canvas.create_oval(0, 0, 0, 0, fill="#42B883",
                                       outline="#164D34", width=2, tags=("eye",)),
            "pupil": canvas.create_oval(0, 0, 0, 0, fill="#06110B",
                                        outline="", tags=("eye",)),
            "shine": canvas.create_oval(0, 0, 0, 0, fill="white",
                                        outline="", tags=("eye",)),
            "shine2": canvas.create_oval(0, 0, 0, 0, fill="white",
                                         outline="", tags=("eye",)),
        }
        canvas.tag_raise("eye")
        self._animate()

    @staticmethod
    def _smooth(value):
        value = max(0.0, min(1.0, value))
        return value * value * (3 - 2 * value)

    def _blink_amount(self, elapsed):
        amount = 0.0
        for start in self.BLINK_STARTS:
            phase = (elapsed - start) / self.BLINK_DURATION
            if 0.0 <= phase <= 1.0:
                amount = max(amount, self._smooth(1 - abs(2 * phase - 1)))
        return amount

    def _animate(self):
        now = time.monotonic()
        elapsed = now - self.started
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        eye_w = min(220.0, width * 0.36)
        eye_h = eye_w * 0.62
        radius_x = eye_w / 2
        radius_y = eye_h / 2

        rise = self._smooth(elapsed / self.RISE_DURATION)
        center_x = width / 2
        center_y = (height + radius_y + 5) * (1 - rise) + (height * 0.48) * rise
        openness = 1 - self._blink_amount(elapsed - self.RISE_DURATION)
        openness = max(0.025, openness)

        try:
            pointer_x, pointer_y = self.canvas.winfo_pointerxy()
            pointer_x -= self.canvas.winfo_rootx()
            pointer_y -= self.canvas.winfo_rooty()
        except tk.TclError:
            pointer_x, pointer_y = center_x, center_y

        if elapsed >= self.RISE_DURATION + self.BLINK_STARTS[-1] + self.BLINK_DURATION:
            dx = pointer_x - center_x
            dy = pointer_y - center_y
        else:
            dx = dy = 0.0
        distance = math.hypot(dx, dy)
        max_iris_offset = radius_x * 0.24
        if distance > max_iris_offset and distance:
            dx *= max_iris_offset / distance
            dy *= max_iris_offset / distance

        iris_x = center_x + dx
        iris_y = center_y + dy * openness
        iris_rx = radius_x * 0.38
        iris_ry = radius_y * 0.48 * openness
        pupil_rx = iris_rx * 0.43
        pupil_ry = iris_ry * 0.58

        self.canvas.coords(self.items["sclera"], center_x - radius_x, center_y - radius_y * openness,
                           center_x + radius_x, center_y + radius_y * openness)
        self.canvas.coords(self.items["iris"], iris_x - iris_rx, iris_y - iris_ry,
                           iris_x + iris_rx, iris_y + iris_ry)
        self.canvas.coords(self.items["pupil"], iris_x - pupil_rx, iris_y - pupil_ry,
                           iris_x + pupil_rx, iris_y + pupil_ry)
        self.canvas.coords(self.items["shine"], iris_x - iris_rx * 0.35 - 2,
                           iris_y - iris_ry * 0.35 - 2,
                           iris_x - iris_rx * 0.35 + 5,
                           iris_y - iris_ry * 0.35 + 5)
        self.canvas.coords(self.items["shine2"], iris_x + iris_rx * 0.30 - 1,
                           iris_y + iris_ry * 0.28 - 1,
                           iris_x + iris_rx * 0.30 + 2,
                           iris_y + iris_ry * 0.28 + 2)
        if openness < 0.2 or rise < 0.98:
            self.canvas.itemconfigure(self.items["iris"], state="hidden" if openness < 0.2 else "normal")
            self.canvas.itemconfigure(self.items["pupil"], state="hidden" if openness < 0.2 else "normal")
            self.canvas.itemconfigure(self.items["shine"], state="hidden" if openness < 0.2 else "normal")
            self.canvas.itemconfigure(self.items["shine2"], state="hidden" if openness < 0.2 else "normal")
        else:
            self.canvas.itemconfigure(self.items["iris"], state="normal")
            self.canvas.itemconfigure(self.items["pupil"], state="normal")
            self.canvas.itemconfigure(self.items["shine"], state="normal")
            self.canvas.itemconfigure(self.items["shine2"], state="normal")
        self.canvas.tag_raise("eye")
        self.canvas.after(16, self._animate)


def main():
    root = tk.Tk()
    root.title("Matrix Eye — Tkinter")
    root.geometry("900x650")
    root.minsize(480, 360)
    canvas = tk.Canvas(root, bg="black", highlightthickness=0)
    canvas.pack(fill=tk.BOTH, expand=True)
    root.update_idletasks()
    MatrixRain(canvas)
    Eye(canvas)
    root.mainloop()


if __name__ == "__main__":
    main()