import sys
from pathlib import Path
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

coordinate_multiplier = 2

def read_ibe(filename):
  points = []
  dimensions = None
  with open(filename) as f:
    header = next(f)
    # TODO extract the floating window dimensions
    dimensions = (coordinate_multiplier * 210, coordinate_multiplier * 297)
    for line in f:
      try:
        line = line.replace(";", "").strip()
        if not line:
          break

        x, y = line.split(":")
        x, y = float(x), float(y)
        points.append((round(coordinate_multiplier * x), round(coordinate_multiplier * y)))
      except ValueError as e:
        print(f"Error: `{e}` in `{line}`")

  return points, dimensions

if __name__ == '__main__':
  # read file
  ibe_path = Path(args.ibe_file)
  if not ibe_path.is_file():
    print("Error: ibe file not found.")
    sys.exit(2)

  points, dimensions = read_ibe(ibe_path)

  try:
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

  except KeyboardInterrupt:
    # user control c'd
    pass

  # Quit Pygame
  pygame.quit()
