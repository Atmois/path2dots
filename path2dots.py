#!/usr/bin/env python3

import sys
from pathlib import Path
import argparse
from svgpathtools import svg2paths, parse_path
from functools import cmp_to_key
from math import floor, ceil, sqrt

PITCH = 2 # how close together to place dots in mm
MARGIN = 15.0 # margin surrounding image in mm
A3_LONG_SIDE = 420 # length of the long side of a3 paper in mm. largest the embosser can take
PAPER_SIZES = [
  'a3', 'a4', 'a5'
]
BRAILLE_CELL_SPACING = (6,10) # horizontal and vertical spacing for Braille cell, used to calculate cells per line nad lines per page

# arguments
parser = argparse.ArgumentParser("path2dots")
parser.add_argument("svg_file")
parser.add_argument("--paper-size", "-p", choices=list(PAPER_SIZES), default="a4")
parser.add_argument("--out-file", "-o", default=None)
parser.add_argument("--landscape", "-l", action="store_true", default=False)
args = parser.parse_args(sys.argv[1:])

def calculate_paper_size(paper_size):
  long_side = A3_LONG_SIDE
  for _ in range(PAPER_SIZES.index(paper_size)):
    long_side = long_side / sqrt(2)

  short_side = long_side / sqrt(2)
  return (round(short_side), round(long_side))

def calculate_cell_parameters(paper_width, paper_length):
  horizontal_spacing , vertical_spacing = BRAILLE_CELL_SPACING
  cells_per_line = floor(paper_width / horizontal_spacing)
  lines_per_page = floor(paper_length / vertical_spacing)
  return cells_per_line, lines_per_page

def to_rounded_point(p, scale_factor, rotate, x_offset, y_offset, paper_width):
  def transform(v, scale, translate):
    return (v * scale) + translate

  p1 = transform(p.imag, -scale_factor, paper_width + y_offset) if rotate else transform(p.real, scale_factor, x_offset)
  p2 = transform(p.real, scale_factor, y_offset) if rotate else transform(p.imag, scale_factor, y_offset)

  return (round(p1, 2), round(p2, 2))

def path_to_dots(seg, dots, scale_factor, rotate, x_offset, y_offset, paper_width):
  try:
    step = PITCH / ceil(seg.length() * scale_factor)  
  except ZeroDivisionError:
    # zero length means start == end. plot the start point
    dots.add(to_rounded_point(seg.start, scale_factor, rotate, x_offset, y_offset, paper_width))
    return

  pos = 0
  while pos < 1:
    dots.add(to_rounded_point(seg.point(pos), scale_factor, rotate, x_offset, y_offset, paper_width))
    pos += step
  dots.add(to_rounded_point(seg.point(1), scale_factor, rotate, x_offset, y_offset, paper_width))

def paths_to_dots(paths, attributes, paper_size, rotate, margin):
  def update_bbox(path, xmin, xmax, ymin, ymax):
    x1, x2, y1, y2 = path.bbox()
    xmin = min(xmin or x1, x1)
    ymin = min(ymin or y1, y1)
    xmax = max(xmax or x2, x2)
    ymax = max(ymax or y2, y2)
    return xmin, xmax, ymin, ymax

  def calculate_scale_factor(xmin, xmax, ymin, ymax, paper_width, paper_height):
    scale_factor = paper_width / (xmax - xmin)
    if (ymax - ymin) * scale_factor > paper_height: # too big, do other way
      scale_factor = paper_height / (ymax - ymin)

    return scale_factor

  dots = set() # to avoid including duplicate dots
  xmin, xmax, ymin, ymax = None, None, None, None

  # parse paths and compute bounds
  parsed_paths = []
  for _, v in enumerate(attributes):
    path_d = v.get('d')
    if not path_d:
      print("WARNING: unhandled path ", v)
      continue
    path = parse_path(path_d)
    xmin, xmax, ymin, ymax = update_bbox(path, xmin, xmax, ymin, ymax)
    parsed_paths.append(path)

  # compute scale factor to fit svg to paper
  paper_width = paper_size[0] - (2 * margin)
  paper_height = paper_size[1] - (2 * margin)

  if rotate:
    scale_factor = calculate_scale_factor(ymin, ymax, xmin, xmax, paper_width, paper_height)
  else:
    scale_factor = calculate_scale_factor(xmin, xmax, ymin, ymax, paper_width, paper_height)

  # plot paths as dots
  for path in parsed_paths:
    for seg in path:
      path_to_dots(seg, dots, scale_factor, rotate, margin, margin, paper_width) # that dots array is passed by reference because python is confusing 

  return dots, (xmin * scale_factor, xmax * scale_factor, ymin * scale_factor, ymax * scale_factor)

def ibe_header(paper_width, paper_length):
  chars_per_line, lines_per_page = calculate_cell_parameters(paper_width, paper_length)
  return f"DPA172,CH{chars_per_line},LP{lines_per_page},GS1,MI1,FO0,BI0,TM0,DP2,AT0,BT0,LS1,TD0,PL{paper_length}0,PW{paper_width}0,LO0,MC1;FOR0:0,WX{paper_width},HY{paper_length};"

def write_ibe(dots, bounds, filename, paper_size):
  xmin, xmax, ymin, ymax = bounds
  wx, hy = paper_size

  with open(filename, "w", encoding="utf-8") as f:
    f.write(ibe_header(wx, hy) + "\n")
    for x, y in dots:
      f.write(f"{x:.2f}:{y:.2f}\n")
    f.write(";")

def sort_dots(dots):
  # embosser expects dots sorted by y value then x value, so it can print them in order
  def comp(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    if y1 == y2:
      return x1 - x2

    return y1 - y2

  return sorted(dots, key=cmp_to_key(comp))

if __name__ == '__main__':
  # parse paths
  svg_filepath = Path(args.svg_file)
  if not svg_filepath.is_file():
    print("ERROR: svg file not found.")
    sys.exit(2)

  ibe_filepath = args.out_file or svg_filepath.stem + ".ibe"

  paths, attributes = svg2paths(svg_filepath)

  paper_size = calculate_paper_size(args.paper_size)
  dots, bounds = paths_to_dots(paths, attributes, paper_size, args.landscape, MARGIN)
  dots = sort_dots(list(dots))

  write_ibe(dots, bounds, ibe_filepath, paper_size)
