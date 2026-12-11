#!/usr/bin/env python3

import sys
import argparse
from svgpathtools import svg2paths, parse_path
from functools import cmp_to_key
from math import ceil
from PIL import Image

PITCH = 2 # how close together to place dots in mm
# paper size in mm
PAPER_SIZES = {
  "a4": (210, 197)
}
# number of Braille cells by paper size
PAPER_CHARS = {
  "a4": (35, 29)
}

# arguments
parser = argparse.ArgumentParser("console-presenter-view")
parser.add_argument("svg_file")
parser.add_argument("--paper-size", choices=list(PAPER_SIZES.keys()), default="a4")
args = parser.parse_args(sys.argv[1:])

def to_rounded_point(p, scale_factor):
  return (round(p.real * scale_factor, 2), round(p.imag * scale_factor, 2))

def path_to_dots(seg, dots, scale_factor):
  step = PITCH / ceil(seg.length() * scale_factor)  
  pos = 0
  while pos < 1:
    dots.add(to_rounded_point(seg.point(pos), scale_factor))
    pos += step
  dots.add(to_rounded_point(seg.point(1), scale_factor))

def paths_to_dots(paths, attributes, paper_size):
  dots = set()
  xmin = None
  xmax = None
  ymin = None
  ymax = None
  def update_bbox(path, xmin, xmax, ymin, ymax):
    x1, x2, y1, y2 = path.bbox()
    xmin = min(xmin or x1, x1)
    ymin = min(ymin or y1, y1)
    xmax = max(xmax or x2, x2)
    ymax = max(ymax or y2, y2)
    return xmin, xmax, ymin, ymax

  # parse paths and compute bounds
  parsed_paths = []
  for _, v in enumerate(attributes):
    path = parse_path(v['d'])
    xmin, xmax, ymin, ymax = update_bbox(path, xmin, xmax, ymin, ymax)
    parsed_paths.append(path)

  # compute scale factor to fit svg to paper
  scale_factor = paper_size[0] / (xmax - xmin)
  if (ymax - ymin) * scale_factor > paper_size[1]: # too big, do other way
    scale_factor = paper_size[1] / (ymax - ymin)
  print(scale_factor)
  # plot paths as dots
  for path in parsed_paths:
    for seg in path:
      path_to_dots(seg, dots, scale_factor) # that dots array is passed by reference because python is confusing 

  # embosser expects dots sorted by y value then x value, so it can print them in order
  dots = list(dots)
  def comp(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return x1 - x2 if y1 == y2 else y1 - y2

  dots = sorted(dots, key=cmp_to_key(comp))
  return dots, (xmin * scale_factor, xmax * scale_factor, ymin * scale_factor, ymax * scale_factor)

def ibe_header(paper_size):
  paper_width, paper_length = PAPER_SIZES[paper_size]
  chars_per_line, lines_per_page = PAPER_CHARS[paper_size]
  return f"DPA172,CH{chars_per_line},LP{lines_per_page},GS1,MI1,FO0,BI0,TM0,DP2,AT0,BT0,LS1,TD0,PL{paper_length}0,PW{paper_width}0,LO0,MC1;FOR0:0,WX{paper_width},HY{paper_length};"

def write_ibe(dots, bounds, filename, paper_size):
  xmin, xmax, ymin, ymax = bounds
  with open(filename, "w", encoding="utf-8") as f:
    f.write(ibe_header(paper_size) + "\n")
    for x, y in dots:
      f.write(f"{x-xmin:.2f} {y-ymin:.2f}\n")

def write_image(dots, bounds, filename):
  xmin, xmax, ymin, ymax = bounds
  width = ceil(xmax - xmin) + 10
  height = ceil(ymax - ymin) + 10
  im = Image.new("RGB", (width, height), "#000")
  for dot in dots:
    x, y = dot
    im.putpixel((round(x - xmin + 5), round(y - ymin + 5)), (0,255,0))
  im.save(filename)

if __name__ == '__main__':
  # parse paths
  paths, attributes = svg2paths(args.svg_file)

  dots, bounds = paths_to_dots(paths, attributes, PAPER_SIZES[args.paper_size])
  print(bounds)
  write_ibe(dots, bounds, args.svg_file + ".ibe", args.paper_size)
  write_image(dots, bounds, args.svg_file + ".jpeg")
