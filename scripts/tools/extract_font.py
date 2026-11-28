"""Dev-time tool: turns font glyphs into SVG path data so the card generators stay
standard-library only and the text renders the same on every device.

Needs fontTools. Usage:
  python3 scripts/tools/extract_font.py name=path.ttf[:wght] ... > scripts/font.json

The checked-in font.json was made from Pixelify Sans and Jersey 10 (both SIL OFL, see ../licenses):
  python3 scripts/tools/extract_font.py big=PixelifySans[wght].ttf:700 body=Jersey10-Regular.ttf > scripts/font.json
"""
import json
import string
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

CHARS = string.ascii_letters + string.digits + " .,:;!?'\"()[]{}<>/\\|+-=_*&%#@$~^`" + "çÇşŞğĞıİöÖüÜ·•’"

out = {}
for arg in sys.argv[1:]:
    name, spec = arg.split("=")
    path, _, wght = spec.partition(":")
    font = TTFont(path)
    if wght:
        font = instancer.instantiateVariableFont(font, {"wght": float(wght)})
    cmap, glyphs, hmtx = font.getBestCmap(), font.getGlyphSet(), font["hmtx"]
    table = {}
    for ch in CHARS:
        if ord(ch) not in cmap:
            continue
        gname = cmap[ord(ch)]
        pen = SVGPathPen(glyphs, ntos=lambda v: str(int(round(v))))
        glyphs[gname].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))  # flip to SVG's y axis
        table[ch] = [hmtx[gname][0], pen.getCommands()]
    out[name] = {"upm": font["head"].unitsPerEm, "cap": getattr(font["OS/2"], "sCapHeight", 0),
                 "xh": getattr(font["OS/2"], "sxHeight", 0), "glyphs": table}
json.dump(out, sys.stdout, ensure_ascii=False, separators=(",", ":"))
