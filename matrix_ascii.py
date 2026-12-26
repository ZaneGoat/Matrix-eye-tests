#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Matrix-style ASCII rain animation with Tkinter.
Run: python3 matrix_ascii.py
"""

import random
import tkinter as tk
import time
from itertools import cycle

# ----------------------------------------------------------------------
# Configuration – tweak any of these to change the look / feel
# ----------------------------------------------------------------------
FONT_FAMILY = "Courier New"   # monospaced font works best
FONT_SIZE   = 14              # size of each character
FPS         = 30              # frames per second (higher = smoother)
COLUMN_DENSITY = 0.75         # 0-1, how many columns are active at once
MIN_SPEED   = 3   # min frames a drop moves one row
MAX_SPEED   = 7   # max frames a drop moves one row
BRIGHT_COLORS = ("#CCFFCC", "#99FF99", "#66FF66")   # head, early tail, later tail
DIM_COLOR   = "#003300"      # after the tail fades out
ASCII_RANGE = (33, 126)      # printable ASCII chars

# ----------------------------------------------------------------------
# Helper: generate a random printable ASCII character
# ----------------------------------------------------------------------
def rand_char():
    return chr(random.randint(*ASCII_RANGE))

# ----------------------------------------------------------------------
# Main animation class
# ----------------------------------------------------------------------
class MatrixRain:
    def __init__(self, master):
        self.master = master
        self.master.title("ASCII Matrix Rain – Tkinter")
        self.master.configure(bg="black")
        self.canvas = tk.Canvas(master,
                                bg="black",
                                highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Bind resize to rebuild the grid
        self.master.bind("<Configure>", self._on_resize)

        # Internal state that will be rebuilt on resize
        self._reset_grid()

        # Start the animation loop
        self._last_time = time.time()
        self._frame = 0
        self._run()

    # ------------------------------------------------------------------
    # Re-create the character grid whenever the window size changes
    # ------------------------------------------------------------------
    def _reset_grid(self):
        self.canvas.delete("all")
        self.width_px = self.canvas.winfo_width()
        self.height_px = self.canvas.winfo_height()

        # Estimate number of columns / rows based on font size
        self.char_w = FONT_SIZE * 0.6   # approx. width of a monospaced char
        self.char_h = FONT_SIZE * 1.2   # approx. height (includes line-spacing)

        self.cols = max(1, int(self.width_px // self.char_w))
        self.rows = max(1, int(self.height_px // self.char_h))

        # Store text-item IDs in a 2-D list: canvas_items[col][row]
        self.canvas_items = [[None for _ in range(self.rows)] for _ in range(self.cols)]

        # Create all text items (they start invisible)
        for col in range(self.cols):
            for row in range(self.rows):
                x = col * self.char_w + self.char_w / 2
                y = row * self.char_h + self.char_h / 2
                txt_id = self.canvas.create_text(
                    x, y,
                    text=" ",
                    fill=DIM_COLOR,
                    font=(FONT_FAMILY, FONT_SIZE),
                    anchor="center")
                self.canvas_items[col][row] = txt_id

        # Create a list of “drops” – one per column (some may stay idle)
        self.drops = []
        for col in range(self.cols):
            if random.random() < COLUMN_DENSITY:
                self._spawn_drop(col)

    # ------------------------------------------------------------------
    # Spawn a new falling drop in a given column
    # ------------------------------------------------------------------
    def _spawn_drop(self, col):
        drop = {
            "col": col,
            "row": random.randint(-self.rows, 0),  # start above view
            "speed": random.randint(MIN_SPEED, MAX_SPEED),
            "timer": 0,          # counts frames until next move
            "length": random.randint(8, 20),  # how many characters visible at once
        }
        self.drops.append(drop)

    # ------------------------------------------------------------------
    # Main animation loop, called every ~1/FPS seconds
    # ------------------------------------------------------------------
    def _run(self):
        now = time.time()
        elapsed = now - self._last_time
        # Guard against a very slow frame (e.g. when you move the window)
        if elapsed >= 1.0 / FPS:
            self._update()
            self._last_time = now
        self.master.after(1, self._run)   # schedule next check ASAP

    # ------------------------------------------------------------------
    # One frame of animation
    # ------------------------------------------------------------------
    def _update(self):
        # Fade all characters a little each frame (creates a trailing effect)
        for col in range(self.cols):
            for row in range(self.rows):
                txt_id = self.canvas_items[col][row]
                current = self.canvas.itemcget(txt_id, "fill")
                # If it already is the dim color, keep it dim
                if current == DIM_COLOR:
                    continue
                # Simple fade: once a character has been shown for a while,
                # switch it to the dim colour.
                self.canvas.itemconfig(txt_id, fill=DIM_COLOR)

        # Update each active drop
        for drop in list(self.drops):  # copy because we may modify the list
            drop["timer"] += 1
            if drop["timer"] >= drop["speed"]:
                drop["timer"] = 0
                drop["row"] += 1

                # Draw the head of the drop
                head_r = drop["row"]
                if 0 <= head_r < self.rows:
                    txt_id = self.canvas_items[drop["col"]][head_r]
                    self.canvas.itemconfig(txt_id,
                                           text=rand_char(),
                                           fill=BRIGHT_COLORS[0])

                # Draw the tail (previous positions) with fading colours
                for i, color in enumerate(BRIGHT_COLORS[1:], start=1):
                    tail_r = head_r - i
                    if 0 <= tail_r < self.rows:
                        txt_id = self.canvas_items[drop["col"]][tail_r]
                        self.canvas.itemconfig(txt_id,
                                               text=rand_char(),
                                               fill=color)

                # Anything older than the tail becomes the dim colour
                dim_r = head_r - len(BRIGHT_COLORS) - 1
                if 0 <= dim_r < self.rows:
                    txt_id = self.canvas_items[drop["col"]][dim_r]
                    self.canvas.itemconfig(txt_id,
                                           text=rand_char(),
                                           fill=DIM_COLOR)

                # If the head fell off the bottom, recycle the drop
                if drop["row"] - drop["length"] > self.rows:
                    self.drops.remove(drop)
                    # Start a new drop after a short random pause
                    self.master.after(random.randint(200, 1200),
                                      lambda c=drop["col"]: self._spawn_drop(c))

    # ------------------------------------------------------------------
    # Window-resize handler – rebuild everything to keep the grid crisp
    # ------------------------------------------------------------------
    def _on_resize(self, event):
        # Debounce rapid resize events
        if hasattr(self, "_resize_id"):
            self.master.after_cancel(self._resize_id)
        self._resize_id = self.master.after(200, self._reset_grid)

# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    # Make the window start at a nice size but allow full-screen resize
    root.geometry("800x600")
    MatrixRain(root)
    root.mainloop()
