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

def get_dimensions(header):
  start_index = header.find("FOR")
  header = header[start_index + 4:]
  wx_index = header.index("WX") + 2
  wx_offset = header[wx_index:].find(",")
  hy_index = header.index("HY") + 2
  hy_offset = header[hy_index:].find(";")
  wx = int(header[wx_index:wx_index + wx_offset])
  hy = int(header[hy_index:hy_index + hy_offset])

  return (coordinate_multiplier * wx, coordinate_multiplier * hy)

def read_ibe(filename):
  points = []
  dimensions = None
  with open(filename) as f:
    header = next(f)
    dimensions = get_dimensions(header)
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
