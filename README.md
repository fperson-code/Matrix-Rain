# Matrix Rain Effect

Simple Matrix-style falling characters animation made with Pygame.

## What it does

Creates that cool green falling text effect from The Matrix movies. Pretty fun to watch!

## How to run

Install pygame:
```bash
pip install pygame
```

Run it:
```bash
python matrix_rain.py
```

## Controls

- **SPACE** - restart the animation
- **F** - show/hide FPS counter
- **ESC** - close the window

## Customize it

You can change stuff at the top of the file:

```python
WIDTH = 800          # window width
HEIGHT = 600         # window height
FPS = 60            # how fast it runs
COLUMN_DENSITY = 20  # space between columns (lower = more rain)
```

Play around with the numbers and see what happens!

## Optional

If you want the authentic Matrix font, put `matrix.code.nfi.otf` in an `assets/fonts/` folder. Otherwise it'll just use a default font.

## Requirements

- Python 3.7 or newer
- Pygame

That's it!

---

Made by FPERSON
