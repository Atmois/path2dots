# path2dots

Convert an SVG image into dots to be printed on the Braille embosser.

## Vtracer to make a raster into a vector

> And then use the script to convert the vector back into a raster? That doesn't make any sense at all.

From https://github.com/visioncortex/vtracer#js-repo-pjax-container
Using vtracer, convert to a b/w image
```
./vtracer in.png out.svg --preset bw
```

## HBTG: like IBTG but worse in a multitude of ways

Python dependencies
```
svgpathtools # (via pip)
```

```
python3 path2dots.py file.svg
```
