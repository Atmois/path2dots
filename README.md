# path2dots

Convert an SVG image into dots to be printed on the Braille embosser.

## HBTG: like IBTG but worse in a multitude of ways

It's a python script that takes an `svg` and converts it into `ibe` (Index Braille) file. also creates a `jpeg` with green pixels where the Braille dots will be, for previewing. 

## Usage

```
python3 path2dots.py file.svg
```
It creates `file.svg.ibe` and `file.svg.jpeg`.


Specify paper size with `--paper-size` argument. I only implemented `a4` so far.

## Installation

Make yoruself a virtual environment and install the dependencies.
```
python3 -m venv env
source ./env/bin/activate
```

Then `pip33 install` the following
```
svgpathtools # for parsing the svg
pillow # for PIL, draws the jpeg
```

## Vtracer to make a raster into a vector

> And then use the script to convert the vector back into a raster? That doesn't make any sense at all.

[Vtracer](https://github.com/visioncortex/vtracer) is a script fro converting raster images to vector graphics. The following converts to a black and white image. 
```
./vtracer in.png out.svg --preset bw
```
