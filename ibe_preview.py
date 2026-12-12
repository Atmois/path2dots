import sys
import argparse
import pygame

COLOURS = {
  "black": (0,0,0),
  "green": (0,255,0)
}

# arguments
parser = argparse.ArgumentParser("ibe_preview")
parser.add_argument("ibe_file")
args = parser.parse_args(sys.argv[1:])

points = []
dimensions = None
mul = 2

with open(args.ibe_file) as f:
  header = next(f)
  # TODO extract the floating window dimensions
  dimensions = (mul * 210, mul * 297)
  for line in f:
    try:
      line = line.replace(";", "").strip()
      if not line:
        break

      x, y = line.split(":")
      x, y = float(x), float(y)
      points.append((round(mul * x), round(mul * y)))
    except ValueError as e:
      print(f"Error: `{e}` in `{line}`")

# Initialize Pygame
pygame.init()

# Set up the game window
screen = pygame.display.set_mode(dimensions)
screen.fill(COLOURS["black"])
pygame.display.set_caption("Braille Preview")

# Game loop
running = True
changed = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False

  if changed:
    for point in points:
      screen.set_at(point, COLOURS["green"])

    pygame.display.update()
    changed = False

# Quit Pygame
pygame.quit()