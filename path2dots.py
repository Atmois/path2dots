#!/usr/bin/env python3

import sys
import argparse
from svgpathtools import svg2paths, parse_path
from functools import cmp_to_key
from math import ceil
from PIL import Image

PITCH = 2

# arguments
parser = argparse.ArgumentParser("console-presenter-view")
parser.add_argument("svg_file")
args = parser.parse_args(sys.argv[1:])

def to_rounded_point(p):
  return (round(p.real, 2), round(p.imag, 2))

def path_to_dots(seg, dots):
  step = PITCH / ceil(seg.length())  
  pos = 0
  while pos < 1:
    dots.add(to_rounded_point(seg.point(pos)))
    pos += step
  dots.add(to_rounded_point(seg.point(1)))

def paths_to_dots(paths, attributes):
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

  for _, v in enumerate(attributes):
    path = parse_path(v['d'])
    xmin, xmax, ymin, ymax = update_bbox(path, xmin, xmax, ymin, ymax)
    for seg in path:
      path_to_dots(seg, dots)

  dots = list(dots)
  def comp(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return x1 - x2 if y1 == y2 else y1 - y2

  dots = sorted(dots, key=cmp_to_key(comp))
  return dots, (xmin, xmax, ymin, ymax)

def write_image(dots, size, filename):
  w, h = size
  im = Image.new("RGB", (round(w) + 10, round(h) + 10), "#000")
  for dot in dots:
    x, y = dot
    im.putpixel((round(x), round(y)), (0,255,0))
  im.save(filename)

if __name__ == '__main__':
  # parse paths
  paths, attributes = svg2paths(args.svg_file)

  dots, bounds = paths_to_dots(paths, attributes)
  print(dots)
  xmin, xmax, ymin, ymax = bounds
  write_image(dots, (xmax, ymax), args.svg_file + ".jpeg")
