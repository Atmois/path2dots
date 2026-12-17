# path2dots

Convert an SVG image into dots to be printed on the Braille embosser.

## HBTG: like IBTG but worse in a multitude of ways

![Screenshot showing a CLI printing the first 25 lines of a generated IBE file, which consists of a header followed by a list of co-ordinates. On the right is a window showing the preview, with dots plotted as green pixels on a black background. The image shows a snowman.](./screenshot.png)

It's a python script that takes an `svg` and converts it into `ibe` (Index Braille) file. To preview the file, use `ibe_preview.py`

## Usage

```sh
python3 path2dots.py file.svg
```
It creates `file.ibe` (with the same name as input file).

Optionally specify paper size with `--paper-size` argument. I only implemented `a4` so far. Optionally specify output file with `--out-file`.

Script usage, printed with `-h` option:
```sh
usage: path2dots [-h] [--paper-size {a4}] [--out-file OUT_FILE] svg_file

positional arguments:
  svg_file

options:
  -h, --help            show this help message and exit
  --paper-size, -p {a4}
  --out-file, -o OUT_FILE
```

## Sit back and admire your handywork

The `ibe_preview` script opens a Pygame window and draws green pixels where the dots will be plotted, rounded to the nearest 0.5mm.
```sh
python3 ibe_preview.py angry-face.ibe
```

Script usage, printed with `-h` option:
```sh
usage: ibe_preview [-h] ibe_file

positional arguments:
  ibe_file

options:
  -h, --help  show this help message and exit
```

## Installation

### General

Make yourself a virtual environment and install the dependencies:
```sh
python3 -m venv env --system-site-packages
source ./env/bin/activate
```

Then use pip to install the dependencies:
```sh
pip3 install svgpathtools # for parsing the svg
```

### For the Visualiser

Also depends on `pygame`, installed via `pip`, or via package manager, e.g:
```sh
sudo apt install python3-pygame
```
or
```sh
sudo dnf install python3-pygame
```

## Vtracer to make a raster into a vector

> And then use the script to convert the vector back into a raster? That doesn't make any sense at all.

[Vtracer](https://github.com/visioncortex/vtracer) is a script for converting raster images to vector graphics. The following converts to a black and white image.
```sh
./vtracer in.png out.svg --preset bw
```
