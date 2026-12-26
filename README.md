# Matrix Eye Experiments

This repository contains 15 independent desktop-art experiments: animated Matrix-style eyes and rain, eye-and-cat companions, and moon-cat overlays. There is no combined launcher; run the script you want.

## Requirements and setup

- Python 3.8 or newer with Tkinter/Tcl-Tk for the Python apps. On Windows, install a Python distribution that includes Tcl/Tk.
- Pillow is required for `Christmas_Globe.pyw`. Install it with `py -3 -m pip install pillow`. The eye-and-cat scripts that use Pillow also include simpler drawing fallbacks.
- The `.cmd` apps are Windows-only and use the built-in Windows PowerShell, WPF, and Windows Forms.

Run commands from the repository folder in PowerShell. Use `pyw` for windowed Python scripts to avoid opening a console window:

```powershell
pyw -3 ".\Christmas_Globe.pyw"
pyw -3 ".\Click Me.pyw"
pyw -3 ".\Click_It.pyw"
pyw -3 ".\Click_Me.pyw"
pyw -3 ".\EyeCat.pyw"
pyw -3 ".\FriendS.pyw"
pyw -3 ".\floating_eye.pyw"
pyw -3 ".\floating_eye_v2.pyw"
py -3 ".\matrix_ascii.py"
py -3 ".\matrix_eye.py"
py -3 ".\matrix_eye_ultra.py"
```

On Windows, after reviewing a `.cmd` file, run it from PowerShell with `.\Eveyday.cmd`, `.\Moon_Cat.cmd`, `.\Moon_Cat2.cmd`, or `.\Moon_Cat3.cmd` (or launch it from Explorer).

## What each file does

| File | Description |
| --- | --- |
| `Christmas_Globe.pyw` | Pillow-rendered Christmas snow globe with a cat, falling snow, wishes, and a Windows start-with-PC option. |
| `Click Me.pyw` | Small floating Matrix eye-and-cat companion with animated rain, cursor tracking, themes, and click reactions. |
| `Click_It.pyw` | Eye-and-cat desktop companion in separate movable windows, with display, theme, and startup options. |
| `Click_Me.pyw` | Eye-and-cat companion with detailed eye and fur artwork, separate windows, and configurable appearance. |
| `EyeCat.pyw` | Another eye-and-cat companion variant with animated expressions, separate display options, and Windows startup support. |
| `FriendS.pyw` | Eye-and-cat companion with detailed textured artwork, adjustable themes, movement, and display options. |
| `floating_eye.pyw` | Minimal floating Matrix eye with rain, color themes, wandering, and click-to-talk behavior. |
| `floating_eye_v2.pyw` | Expanded floating eye with cursor-chasing, clock and focus-timer options, resizing, and animated reactions. |
| `matrix_ascii.py` | Resizable Tkinter window showing falling printable-ASCII rain. |
| `matrix_eye.py` | Matrix rain with an eye that rises, blinks, and follows the mouse pointer. |
| `matrix_eye_ultra.py` | Interactive Matrix-eye scene with themes, rain, laser and shockwave effects, glitch mode, and fullscreen toggle. |
| `Eveyday.cmd` | Customizable Windows moon-cat overlay that follows the real sun/moon at its configured location, with appearance and startup settings. |
| `Moon_Cat.cmd` | Windows moon-phase overlay with a cat, live sky position, click messages, resizing, and startup option. |
| `Moon_Cat2.cmd` | Windows moon-and-cat overlay with a procedurally rendered lunar surface and live phase/position information. |
| `Moon_Cat3.cmd` | Customizable Windows moon-and-cat overlay with a rendered moon, size/transparency/eye options, and startup setting. |

## Controls and safety

Most floating Python companions can be dragged, have a right-click menu, and close with `Esc`; available menu options vary by script. `matrix_eye_ultra.py` uses keyboard controls: `Enter` or `Space` wakes the eye, `T` changes theme, `G` toggles glitch, `F` toggles fullscreen, `H` hides help, `R` restarts, and `Esc` quits. Its left mouse button fires while held; right-click creates a shockwave.

Review the `.cmd` source before running it. Each launches embedded PowerShell in a hidden window with `-ExecutionPolicy Bypass` and writes a current-user Windows startup registry entry on first run; its menu can remove that entry. `Christmas_Globe.pyw` also enables Windows startup by default on first run; other Python startup options are opt-in.
