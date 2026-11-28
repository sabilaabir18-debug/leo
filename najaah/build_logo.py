"""Builds the Success Visa logo as pure vector SVG (text converted to outlines).

Run:  python3 build_logo.py
Needs: fonttools, uharfbuzz, fonts Inter (Bold) and Noto Naskh Arabic (Bold) installed.
Outputs SVG files next to this script; render_png.js turns them into PNGs.
"""
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
LATIN_FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
ARABIC_FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"

RED = "#C3141B"
INK = "#111111"


def text_path(font_path, text, size, cx, baseline, tracking=0.0, rtl=False):
    """Shape text with HarfBuzz and return an SVG path 'd' centred on cx."""
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if rtl:
        buf.direction = "rtl"
    hb.shape(font, buf, {"kern": True, "liga": True})

    tt = TTFont(font_path)
    glyph_set = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    upem = tt["head"].unitsPerEm
    scale = size / upem
    track = tracking * upem

    placements, x = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        placements.append((order[info.codepoint], x + pos.x_offset, pos.y_offset))
        x += pos.x_advance + track
    total = x - track
    left = cx - total * scale / 2

    pen = SVGPathPen(glyph_set)
    for name, gx, gy in placements:
        t = (scale, 0, 0, -scale, left + gx * scale, baseline - gy * scale)
        glyph_set[name].draw(TransformPen(pen, t))
    return pen.getCommands()


def emblem(red, ink):
    """The circular mark: swoosh, inner red arc, plane, sparkles, graduate figure."""
    return f"""
  <g id="emblem">
    <!-- outer swoosh: crescent that tapers at both ends -->
    <path fill="{ink}" d="M 632 216 A 212 212 0 1 0 656 596 A 220 220 0 1 1 632 216 Z"/>
    <!-- thin inner red arc -->
    <path fill="none" stroke="{red}" stroke-width="4" stroke-linecap="round"
          d="M 540 222 A 190 190 0 0 0 548 590"/>
    <!-- plane -->
    <g transform="translate(676 252) rotate(-38) scale(1.15)" fill="{ink}">
      <path d="M -22 -3 L 6 -3 L -6 -22 L 2 -22 L 18 -3 L 26 -3 C 31 -3 31 3 26 3
               L 18 3 L 2 22 L -6 22 L 6 3 L -22 3 L -27 10 L -31 10 L -28 0 L -31 -10 L -27 -10 Z"/>
    </g>
    <!-- sparkles -->
    <path fill="{red}" d="M 660 196 Q 662 208 674 210 Q 662 212 660 224 Q 658 212 646 210 Q 658 208 660 196 Z"/>
    <path fill="{red}" d="M 632 222 Q 633 229 640 230 Q 633 231 632 238 Q 631 231 624 230 Q 631 229 632 222 Z"/>
    <!-- graduate: cap -->
    <path fill="{red}" d="M 516 296 L 576 276 L 642 296 L 580 318 Z"/>
    <path fill="{red}" d="M 544 310 L 610 310 L 606 336 C 588 344 566 344 548 336 Z"/>
    <path fill="none" stroke="{red}" stroke-width="4" stroke-linecap="round" d="M 626 298 L 626 332"/>
    <circle cx="626" cy="336" r="6" fill="{red}"/>
    <!-- head -->
    <circle cx="577" cy="376" r="30" fill="{red}"/>
    <!-- body: V-shaped figure with raised arms -->
    <path fill="{red}" d="M 498 352 C 512 440 536 526 568 590
                          C 592 506 626 428 696 370
                          C 648 380 606 412 580 462
                          C 562 436 530 394 498 352 Z"/>
  </g>"""


def svg(content, bg=None, viewbox="0 0 1080 1080", w=1080, h=1080):
    vx, vy, vw, vh = viewbox.split()
    rect = f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" width="{w}" height="{h}">'
            f"<title>Success Visa</title>{rect}{content}\n</svg>\n")


def main():
    en = text_path(LATIN_FONT, "SUCCESS VISA", 104, 540, 760, tracking=0.02)
    ar = text_path(ARABIC_FONT, "نـــجـــاح", 140, 540, 900, rtl=True)

    def full(red, ink):
        return (emblem(red, ink)
                + f'\n  <path fill="{ink}" d="{en}"/>\n  <path fill="{ink}" d="{ar}"/>')

    files = {
        "success-visa-logo.svg": svg(full(RED, INK), bg="#FFFFFF"),
        "success-visa-logo-transparent.svg": svg(full(RED, INK)),
        "success-visa-logo-white.svg": svg(full("#FFFFFF", "#FFFFFF")),
        "success-visa-logo-on-dark.svg": svg(full(RED, "#FFFFFF"), bg="#111111"),
        # square icon, cropped tight around the emblem (profile pictures, favicon)
        "success-visa-icon.svg": svg(emblem(RED, INK), bg="#FFFFFF",
                                     viewbox="262 162 496 496", w=1080, h=1080),
    }
    for name, data in files.items():
        (OUT / name).write_text(data, encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    main()
