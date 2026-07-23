"""
receipt_image.py
Overlays donation data onto the Thaagam Foundation receipt template.

Template size : 1513 x 1039 px
White box     : cols 431→1441,  rows 158→821
Dark meta strip (left panel, below header): rows 178→330
"""

from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Template pixel coordinates (measured from receipt_template.png 1513x1039)
# ---------------------------------------------------------------------------
BOX_LEFT   = 472    # safe inner margin from left border
BOX_TOP    = 280    # safe inner margin from top border
BOX_RIGHT  = 1625   # safe inner margin from right border
BOX_BOTTOM = 300   # safe inner margin from bottom border

META_RECT  = (18, 270, 395, 380)
META_X     = 36
META_Y1    = 284
META_Y2    = 334

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
RED_ACCENT = (204, 0,   0)

# ---------------------------------------------------------------------------
# Font loading
# ---------------------------------------------------------------------------
# The template uses a casual, rounded marker/handwriting-style face, not
# Arial. Arial also doesn't exist on Linux, so the old `C:\Windows\Fonts`
# path silently fell back to PIL's tiny bitmap default font, which is why
# sizing/wrapping looked broken. This resolves a real font on any OS:
#
#   1. A font bundled next to this script (./fonts/<name>) — put Kalam,
#      or whatever face you want to match the template, here for guaranteed
#      results regardless of what's installed on the machine.
#   2. Common per-OS system locations.
#   3. DejaVu Sans, which ships with Pillow itself, as a last resort so the
#      script never silently degrades to the unusable bitmap default.
FONT_DIR = Path(__file__).parent / "fonts"

_SEARCH_DIRS = [
    FONT_DIR,                                   # bundled fonts (preferred)
    Path(r"C:\Windows\Fonts"),                   # Windows
    Path("/usr/share/fonts/truetype/dejavu"),    # Linux (DejaVu)
    Path("/usr/share/fonts/truetype/google-fonts"),
    Path("/Library/Fonts"),                      # macOS
    Path("/System/Library/Fonts"),               # macOS
]

def _find_font(candidates: list[str]) -> Path | None:
    for directory in _SEARCH_DIRS:
        for name in candidates:
            fpath = directory / name
            if fpath.exists():
                return fpath
    return None

def _font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    fpath = _find_font(candidates)
    if fpath is not None:
        return ImageFont.truetype(str(fpath), size)
    # Absolute fallback: DejaVuSans ships inside Pillow's own package data,
    # so this always works even with zero fonts on the system.
    try:
        return ImageFont.truetype(
            str(Path(ImageFont.__file__).parent / "fonts" / "DejaVuSans.ttf"), size
        )
    except OSError:
        return ImageFont.load_default()

# ---------------------------------------------------------------------------
# Text-measurement helpers (textbbox-based — accurate for any font/size)
# ---------------------------------------------------------------------------
def _tw(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    """Pixel width of `text` rendered in `font`."""
    if not text:
        return 0
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]

def _line_height(draw: ImageDraw.ImageDraw, font) -> int:
    """Full ascent+descent line height using a glyph sample that has both."""
    bbox = draw.textbbox((0, 0), "Ağy", font=font)  # ascender + descender
    return bbox[3] - bbox[1]

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def generate_receipt_image(
    name: str,
    amount: str,
    bottle_count: str,
    receipt_id: str,
    today: str,
) -> None:
    template_path = Path("images/receipt_template.png")
    output_dir    = Path("receipts")
    output_dir.mkdir(exist_ok=True)

    img  = Image.open(template_path).convert("RGB")
    draw = ImageDraw.Draw(img)

    # ── Fonts ────────────────────────────────────────────────────────────
    # Short Stack is an upright, monoline, stencil-flat handwriting face —
    # it matches the template's actual look (flat-topped "A", no italic
    # slant) far better than a cursive/marker font like Kalam does.
    # It only ships one weight, so "bold" highlights reuse the same file
    # and are set apart by colour instead of a heavier stroke.


    # font_meta = _font(["ShortStack-Regular.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"], 28)
    # font_body = _font(["ShortStack-Regular.ttf", "arial.ttf", "DejaVuSans.ttf"], 25)
    # font_bold = _font(["ShortStack-Regular.ttf", "arial.ttf", "DejaVuSans.ttf"], 25)

    # font_meta = _font(["PatrickHand-Regular.ttf"], 32)
    # font_body = _font(["PatrickHand-Regular.ttf"], 32)
    # font_bold = _font(["PatrickHand-Regular.ttf"], 32)

    font_meta = _font(["Nunito-Bold.ttf"], 30)
    font_body = _font(["Nunito-VariableFont_wght.ttf"], 28)
    font_bold = _font(["Nunito-VariableFont_wght.ttf"], 28)
    
    # ── 1. Meta backing rect + DONATED ON + RECEIPT ID ──────────────────
    # draw.rectangle(META_RECT, fill=(20, 20, 20))
    # draw.text((META_X, META_Y1), f"DONATED ON: {today}",      font=font_meta, fill=WHITE)
    # draw.text((META_X, META_Y2), f"RECEIPT ID: {receipt_id}", font=font_meta, fill=WHITE)

    # ── 2. Body text inside the white box ────────────────────────────────
    PAD    = 28
    tx     = BOX_LEFT + PAD
    ty     = BOX_TOP  + PAD
    max_w  = BOX_RIGHT - BOX_LEFT - PAD * 2

    line_h   = _line_height(draw, font_body) + 10
    para_gap = line_h + 6

    # Wrap width in characters, based on the font's *actual* average glyph
    # width (float, not the old truncating `//` which under-wrapped text
    # and let lines run past the box on some fonts/sizes).
    sample  = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ "
    avg_cw  = max(1.0, _tw(draw, sample, font_body) / len(sample))
    wrap_w  = max(20, int(max_w / avg_cw))

    # ── Helper: draw one line that may have a coloured/bold token inside ──
    def draw_mixed(x: int, y: int,
                   before: str, highlight: str, after: str,
                   h_colour=RED_ACCENT) -> None:
        draw.text((x, y), before, font=font_body, fill=BLACK)
        cx = x + _tw(draw, before, font_body)
        draw.text((cx, y), highlight, font=font_bold, fill=h_colour)
        cx += _tw(draw, highlight, font_bold)
        draw.text((cx, y), after, font=font_body, fill=BLACK)

    # ── Salutation: "Dear NAME" (left-aligned, name bold red) ─────────────
    draw.text((tx, ty), "Dear ", font=font_body, fill=BLACK)
    cx = tx + _tw(draw, "Dear ", font_body)
    draw.text((cx, ty), name.upper(), font=font_bold, fill=RED_ACCENT)
    ty += line_h + 4

    # ── Para 1: thank-you with Rs AMOUNT highlighted ───────────────────────
    para1 = (
        f"We sincerely thank you for your generous gift to our organization "
        f"of Rs __AMT__. We are truly grateful for your support."
    )
    for line in textwrap.wrap(para1, width=wrap_w):
        if "__AMT__" in line:
            before, after = line.split("__AMT__", 1)
            draw_mixed(tx, ty, before, amount, after)
        else:
            draw.text((tx, ty), line, font=font_body, fill=BLACK)
        ty += line_h
    ty += para_gap

    # ── Para 2: contribution with BOTTLE count highlighted ─────────────────
    para2 = (
        f"Through your contribution, we will provide __BOT__ water bottle(s) "
        f"to people in need on {today}. Access to clean drinking water "
        f"is essential, and your support helps quench thirst and promote health."
    )
    for line in textwrap.wrap(para2, width=wrap_w):
        if "__BOT__" in line:
            before, after = line.split("__BOT__", 1)
            draw_mixed(tx, ty, before, bottle_count, after)
        else:
            draw.text((tx, ty), line, font=font_body, fill=BLACK)
        ty += line_h
    ty += para_gap

    # ── Para 3: closing ─────────────────────────────────────────────────────
    closing = (
        "Your kindness is making a meaningful impact in the lives of many.\n"
        "You truly made a difference today."
    )
    for line in closing.split("\n"):
        draw.text((tx, ty), line, font=font_body, fill=BLACK)
        ty += line_h

    # ── Save ─────────────────────────────────────────────────────────────────
    img.save(output_dir / f"{receipt_id}.png")


if __name__ == "__main__":
    generate_receipt_image(
        name="Saurav Kumar",
        amount="20",
        bottle_count="2",
        receipt_id="1GRTAR",
        today="2026-07-17",
    )
    print("Saved receipts/1GRTAR.png")