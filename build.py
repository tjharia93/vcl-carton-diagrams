#!/usr/bin/env python3
"""Generate VCL-branded corrugated carton type diagrams (flat net + 3D)."""
import os, cairosvg

OUT = os.path.dirname(os.path.abspath(__file__))
CW, CH = 1000, 400          # canvas

# VCL brand palette
BLUE   = "#2B3990"
BLUE_D = "#1a2460"
BLUE_M = "#3d52c4"
WASH   = "#edf0fb"
LIGHT  = "#c8ceef"
INK    = "#1C1E2E"
INK2   = "#4A4E6A"
INK3   = "#9096B8"
BORDER = "#DDE0F0"
KRAFT  = "#EAD9BC"
KRAFT_T= "#F3E6CC"
KRAFT_D= "#D4BE96"
KRAFT_I= "#C9AE84"
SURF   = "#ffffff"

FONT = "Calibri, 'Segoe UI', sans-serif"
MONO = "'Courier New', monospace"

def panel(x, y, w, h, fill=WASH, stroke=BLUE, sw=3, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} rx="2"/>'

def crease(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BLUE_M}" stroke-width="1.6" stroke-dasharray="6 5"/>'

def label(x, y, t, size=15, fill=INK, font=MONO, anchor="middle", weight="normal"):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>'

def dimtext(x, y, t, anchor="middle"):
    return label(x, y, t, size=13, fill=BLUE, font=MONO, anchor=anchor, weight="bold")

def header(title, subtitle):
    return (
        f'<rect x="0" y="0" width="{CW}" height="62" fill="{BLUE}"/>'
        f'<rect x="0" y="0" width="6" height="{CH}" fill="{BLUE_D}"/>'
        + label(30, 40, title, size=26, fill="#ffffff", font=FONT, anchor="start", weight="bold")
        + label(CW-28, 40, subtitle, size=13.5, fill=LIGHT, font=MONO, anchor="end")
        + f'<line x1="0" y1="62" x2="{CW}" y2="62" stroke="{BLUE_D}" stroke-width="2"/>'
    )

def legend():
    y = CH-18
    return (
        f'<line x1="690" y1="{y-4}" x2="718" y2="{y-4}" stroke="{BLUE}" stroke-width="3"/>'
        + label(726, y, "cut", size=12, fill=INK2, font=FONT, anchor="start")
        + f'<line x1="770" y1="{y-4}" x2="798" y2="{y-4}" stroke="{BLUE_M}" stroke-width="1.6" stroke-dasharray="6 5"/>'
        + label(806, y, "crease / fold", size=12, fill=INK2, font=FONT, anchor="start")
    )

def note(t):
    return label(30, CH-18, t, size=13, fill=INK3, font=FONT, anchor="start")

def svg_wrap(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}">'
            f'<rect width="{CW}" height="{CH}" fill="{SURF}"/>' + body + '</svg>')

# ---------- 3D iso helpers ----------
def box3d(cx, cy, w, d, h, label_txt=""):
    sx, sy = 0.5, 0.28
    fx, fy = cx - w/2, cy
    top = (f'<polygon points="{fx},{fy} {fx+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy} {fx+w},{fy}" '
           f'fill="{KRAFT_T}" stroke="{KRAFT_D}" stroke-width="2"/>')
    side = (f'<polygon points="{fx+w},{fy} {fx+w+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy+h} {fx+w},{fy+h}" '
            f'fill="{KRAFT_D}" stroke="{KRAFT_D}" stroke-width="2"/>')
    front = f'<rect x="{fx}" y="{fy}" width="{w}" height="{h}" fill="{KRAFT}" stroke="{KRAFT_D}" stroke-width="2"/>'
    cap = label(cx, cy+h+30, label_txt, size=13, fill=INK3, font=FONT) if label_txt else ""
    return top + side + front + cap

def opentray3d(cx, cy, w, d, h, label_txt=""):
    """Open-top tray: walls up, interior bottom visible."""
    sx, sy = 0.5, 0.28
    fx, fy = cx - w/2, cy
    # inner bottom (visible through open top)
    bottom = (f'<polygon points="{fx},{fy} {fx+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy} {fx+w},{fy}" '
              f'fill="{KRAFT_I}" stroke="{KRAFT_D}" stroke-width="1.5"/>')
    # shift bottom DOWN to floor of tray
    fy2 = fy + h
    bottom = (f'<polygon points="{fx},{fy2} {fx+d*sx},{fy2-d*sy} {fx+w+d*sx},{fy2-d*sy} {fx+w},{fy2}" '
              f'fill="{KRAFT_I}" stroke="{KRAFT_D}" stroke-width="1.5"/>')
    # back wall (inside)
    backwall = (f'<polygon points="{fx+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy+h} {fx+d*sx},{fy-d*sy+h}" '
                f'fill="{KRAFT_T}" stroke="{KRAFT_D}" stroke-width="1.5"/>')
    side = (f'<polygon points="{fx+w},{fy} {fx+w+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy+h} {fx+w},{fy+h}" '
            f'fill="{KRAFT_D}" stroke="{KRAFT_D}" stroke-width="2"/>')
    front = f'<polygon points="{fx},{fy} {fx+w},{fy} {fx+w},{fy+h} {fx},{fy+h}" fill="{KRAFT}" stroke="{KRAFT_D}" stroke-width="2"/>'
    # top rim opening (front edge lower than back)
    rim = (f'<polygon points="{fx},{fy} {fx+d*sx},{fy-d*sy} {fx+w+d*sx},{fy-d*sy} {fx+w},{fy}" '
           f'fill="none" stroke="{KRAFT_D}" stroke-width="2"/>')
    cap = label(cx, cy+h+30, label_txt, size=13, fill=INK3, font=FONT) if label_txt else ""
    return backwall + bottom + side + front + rim + cap

# =================================================================
# 1. TRAY
# =================================================================
def tray():
    b = header("Tray", "blank_w = W + 2H   |   blank_l = L + 2H   (no glue tab)")
    bx, by = 90, 150
    bw, bh = 230, 130
    H = 52
    b += panel(bx, by, bw, bh, fill=LIGHT)
    b += label(bx+bw/2, by+bh/2, "BASE", size=18, fill=BLUE_D, font=FONT, weight="bold")
    b += dimtext(bx+bw/2, by+bh/2+22, "L x W")
    b += panel(bx, by-H, bw, H, fill=WASH)
    b += panel(bx, by+bh, bw, H, fill=WASH)
    b += panel(bx-H, by, H, bh, fill=WASH)
    b += panel(bx+bw, by, H, bh, fill=WASH)
    for ex in (bx-H, bx+bw):
        b += panel(ex, by-H, H, H, fill="#ffffff", stroke=BLUE_M, sw=1.6, dash="5 4")
        b += panel(ex, by+bh, H, H, fill="#ffffff", stroke=BLUE_M, sw=1.6, dash="5 4")
    b += crease(bx, by, bx+bw, by)
    b += crease(bx, by+bh, bx+bw, by+bh)
    b += crease(bx, by, bx, by+bh)
    b += crease(bx+bw, by, bx+bw, by+bh)
    b += dimtext(bx+bw/2, by-H/2+4, "wall (H)")
    b += dimtext(bx+bw+H/2, by+bh/2+4, "H")
    b += label(bx+bw/2, by+bh+H+24, "corner ears glue / staple the walls", size=12, fill=INK3, font=FONT)
    b += opentray3d(800, 150, 150, 80, 70, "open tray (no lid)")
    b += legend()
    return svg_wrap(b)

# =================================================================
# 2. DIE CUT
# =================================================================
def diecut():
    b = header("Die Cut", "custom blank - shape varies per die")
    ox, oy = 95, 135
    pw, ph = 145, 120
    gx = ox
    b += panel(gx-26, oy, 26, ph, fill="#ffffff", stroke=BLUE, sw=2)
    b += label(gx-13, oy+ph/2, "glue", size=10, fill=INK3, font=FONT)
    for i in range(3):
        b += panel(gx+i*pw, oy, pw, ph, fill=WASH)
        b += crease(gx+i*pw, oy, gx+i*pw, oy+ph)
    b += crease(gx-26, oy, gx-26, oy+ph)
    tx = gx+pw
    b += (f'<path d="M{tx},{oy} L{tx},{oy-44} Q{tx+pw/2},{oy-68} {tx+pw},{oy-44} L{tx+pw},{oy} Z" '
          f'fill="{WASH}" stroke="{BLUE}" stroke-width="3"/>')
    b += (f'<path d="M{tx+pw/2-16},{oy-48} Q{tx+pw/2},{oy-30} {tx+pw/2+16},{oy-48}" '
          f'fill="none" stroke="{BLUE_M}" stroke-width="1.6"/>')
    b += crease(tx, oy, tx+pw, oy)
    b += label(tx+pw/2, oy-50, "tuck", size=12, fill=BLUE, font=MONO, weight="bold")
    for i in range(3):
        x0 = gx+i*pw
        b += (f'<path d="M{x0},{oy+ph} L{x0+18},{oy+ph+44} L{x0+pw-18},{oy+ph+44} L{x0+pw},{oy+ph} Z" '
              f'fill="#ffffff" stroke="{BLUE}" stroke-width="2"/>')
        b += crease(x0, oy+ph, x0+pw, oy+ph)
    b += label(gx+pw*1.5, oy+ph+62, "auto-lock base", size=12, fill=INK3, font=FONT)
    b += box3d(820, 165, 120, 80, 90, "bespoke shape")
    b += note("Any contour, window, hand-hole or locking tab can be cut.")
    b += legend()
    return svg_wrap(b)

# =================================================================
# RSC family
# =================================================================
def rsc(title, sub, both_flaps, descr):
    b = header(title, sub)
    ox, oy = 70, 165
    panels = [("L", 145), ("W", 108), ("L", 145), ("W", 108)]
    ph = 110
    flap = 50
    cx = ox
    for name, pw in panels:
        b += panel(cx, oy-flap, pw, flap, fill=WASH)
        b += label(cx+pw/2, oy-flap/2+4, "flap", size=12, fill=INK2, font=FONT)
        cx += pw
    if both_flaps:
        cx = ox
        for name, pw in panels:
            b += panel(cx, oy+ph, pw, flap, fill=WASH)
            b += label(cx+pw/2, oy+ph+flap/2+4, "flap", size=12, fill=INK2, font=FONT)
            cx += pw
    cx = ox
    for name, pw in panels:
        b += panel(cx, oy, pw, ph, fill=LIGHT)
        b += label(cx+pw/2, oy+ph/2+6, name, size=20, fill=BLUE_D, font=FONT, weight="bold")
        b += crease(cx, oy, cx, oy+ph)
        cx += pw
    b += panel(cx, oy, 30, ph, fill="#ffffff", stroke=BLUE, sw=2)
    b += label(cx+15, oy+ph/2, "tab", size=11, fill=INK3, font=FONT)
    b += crease(cx, oy, cx, oy+ph)
    b += crease(ox, oy, ox+506, oy)
    b += crease(ox, oy+ph, ox+506, oy+ph)
    b += dimtext(ox+253, oy+ph+(flap if both_flaps else 0)+30, "length = 2L + 2W + tab")
    b += dimtext(ox-14, oy+ph/2+4, "H", anchor="end")
    b += box3d(830, 160, 130, 80, 80, "closed RSC")
    b += note(descr)
    b += legend()
    return svg_wrap(b)

diagrams = {
    "01_tray": tray(),
    "02_die_cut": diecut(),
    "03_1_flap_rsc": rsc("1 Flap RSC", "blank_w = H + flap   |   blank_l = 2L + 2W + tab", False,
                          "Flaps on one edge only - single closing panel."),
    "04_2_flap_rsc": rsc("2 Flap RSC", "blank_w = flap + H + flap   |   blank_l = 2L + 2W + tab", True,
                          "Flaps on both ends - standard regular slotted container."),
    "05_3_flap_rsc": rsc("3 Flap RSC", "blank_w = flap + H + flap   |   blank_l = 2L + 2W + tab", True,
                          "Shares the 2-flap blank; closure uses three meeting flaps."),
}

for name, svg in diagrams.items():
    with open(os.path.join(OUT, name+".svg"), "w") as f:
        f.write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(OUT, name+".png"),
                     output_width=CW, output_height=CH, background_color="white")
    print("wrote", name)
print("done")
