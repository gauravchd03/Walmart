#!/usr/bin/env python3
"""Build single-slide PPTX mirroring PRD-Architecture-Diagram.html.

Layout, palette, and labels are kept in sync with the HTML version.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

# Palette (matches CSS root vars in the HTML)
NAVY = RGBColor(0x1F, 0x2A, 0x44)
WALMART_BLUE = RGBColor(0x00, 0x53, 0xE2)
SOFT_BLUE = RGBColor(0xE6, 0xEF, 0xFB)
CTRL_FILL = RGBColor(0xDD, 0xE7, 0xF5)
INGEST_FILL = RGBColor(0xFF, 0xD6, 0x6B)
SURFACE_FILL = RGBColor(0xE8, 0xF3, 0xEC)
SURFACE_LINE = RGBColor(0x2C, 0x6E, 0x49)
FEEDBACK_FILL = RGBColor(0xFD, 0xEC, 0xE0)
FEEDBACK_LINE = RGBColor(0xC9, 0x6E, 0x29)
LINE = RGBColor(0x6E, 0x7B, 0x91)
MUTED = RGBColor(0x57, 0x60, 0x6A)
TEXT = RGBColor(0x1F, 0x2A, 0x44)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LOOP_BG = RGBColor(0xEE, 0xF3, 0xFD)  # tinted equivalent of rgba(0,83,226,.04)

OUT = "/Users/g0c07tk/wibey/PRD-Architecture-Diagram.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def add_box(slide, x, y, w, h, title, *, sub=None, fill=SOFT_BLUE,
            line=WALMART_BLUE, title_size=11, sub_size=8.5,
            color=NAVY, sub_color=MUTED, bold=True, dashed=False):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line
    shp.line.width = Pt(1.25)
    shp.shadow.inherit = False
    if dashed:
        ln = shp.line._get_or_add_ln()
        prstDash = etree.SubElement(ln, qn("a:prstDash"))
        prstDash.set("val", "dash")
    tf = shp.text_frame
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    r.font.size = Pt(title_size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = "Calibri"
    if sub:
        for line_text in sub.split("\n"):
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            r2 = p2.add_run()
            r2.text = line_text
            r2.font.size = Pt(sub_size)
            r2.font.bold = False
            r2.font.color.rgb = sub_color
            r2.font.name = "Calibri"
    return shp


def add_layer_label(slide, x, y, w, h, text):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.margin_left = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = text
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = WALMART_BLUE
    r.font.name = "Calibri"
    return tb


def add_arrow(slide, x1, y1, x2, y2, *, color=LINE, weight=1.25,
              dashed=False):
    line = slide.shapes.add_connector(1, x1, y1, x2, y2)
    line.line.color.rgb = color
    line.line.width = Pt(weight)
    ln = line.line._get_or_add_ln()
    if dashed:
        prstDash = etree.SubElement(ln, qn("a:prstDash"))
        prstDash.set("val", "dash")
    tailEnd = etree.SubElement(ln, qn("a:tailEnd"))
    tailEnd.set("type", "triangle")
    tailEnd.set("w", "med")
    tailEnd.set("h", "med")
    return line


def main():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # White card background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE
    bg.line.fill.background()
    bg.shadow.inherit = False

    # Title bar
    title_h = Inches(0.6)
    tb = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, title_h)
    tb.fill.solid()
    tb.fill.fore_color.rgb = NAVY
    tb.line.fill.background()
    tb.shadow.inherit = False
    tf = tb.text_frame
    tf.margin_left = Inches(0.4)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = "P13N Item Injection & Boost — High-Level Architecture"
    r.font.size = Pt(20)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = "Calibri"

    # Accent stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, title_h,
                                    SLIDE_W, Inches(0.05))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = WALMART_BLUE
    stripe.line.fill.background()
    stripe.shadow.inherit = False

    # Canvas margins
    LEFT = Inches(0.45)
    RIGHT = SLIDE_W - Inches(0.45)
    CANVAS_W = RIGHT - LEFT
    CENTER_X = SLIDE_W // 2

    # Vertical layout
    Y = Inches(0.85)

    def lbl(text):
        nonlocal Y
        add_layer_label(slide, LEFT, Y, Inches(4), Inches(0.22), text)
        Y += Inches(0.25)

    # ---------- INGESTION SOURCES ----------
    lbl("INGESTION SOURCES")
    box_h = Inches(0.45)
    n = 3
    gap = Inches(0.18)
    src_w = (CANVAS_W - gap * (n - 1)) // n
    src_centers = []
    for i, name in enumerate(["Tables", "Excel Lists", "Merch-Curated Shelves"]):
        x = LEFT + (src_w + gap) * i
        add_box(slide, x, Y, src_w, box_h, name,
                fill=INGEST_FILL, line=NAVY, title_size=13)
        src_centers.append(x + src_w // 2)
    Y_INGEST_BOTTOM = Y + box_h
    Y += box_h + Inches(0.18)

    # ---------- INJECTION SERVICE ----------
    inject_w = Inches(8.4)
    inject_x = (SLIDE_W - inject_w) // 2
    inject_h = Inches(0.7)
    add_box(slide, inject_x, Y, inject_w, inject_h,
            "Item Injection Service  [‘059]",
            sub="normalize → validate → tag (source • purpose • aggressiveness_profile: "
                "Aggressive / Standard / Conservative) → publish",
            fill=SOFT_BLUE, line=WALMART_BLUE,
            title_size=13, sub_size=9)
    inject_top = Y
    inject_bottom = Y + inject_h
    inject_cx = inject_x + inject_w // 2
    Y += inject_h + Inches(0.14)

    # arrows from each source -> injection service top
    for cx in src_centers:
        add_arrow(slide, cx, Y_INGEST_BOTTOM, inject_cx, inject_top,
                  color=LINE, weight=1.0)

    # ---------- ITEM STORE ----------
    store_w = Inches(7.8)
    store_x = (SLIDE_W - store_w) // 2
    store_h = Inches(0.55)
    add_box(slide, store_x, Y, store_w, store_h,
            "Discoverability Item Store",
            sub="item_id • source • purpose • profile • impressions • CTR • conv • status",
            fill=SOFT_BLUE, line=WALMART_BLUE,
            title_size=12, sub_size=9)
    store_top = Y
    store_bottom = Y + store_h
    store_cx = store_x + store_w // 2
    Y += store_h + Inches(0.14)

    add_arrow(slide, inject_cx, inject_bottom, store_cx, store_top,
              weight=1.4)

    # ---------- CONTROL LAYER ----------
    lbl("CONTROL LAYER")
    ctl_h = Inches(0.65)
    ctl_w = Inches(4.6)
    ctl_gap = Inches(0.4)
    total_ctl = ctl_w * 2 + ctl_gap
    ctl_start = (SLIDE_W - total_ctl) // 2
    controls = [
        ("Boost Config",
         "Global / per-surface  |  intensity  |  min_impressions"),
        ("Decommission Job  [‘370]",
         "profile-aware CTR/conv thresholds\n+ min-impressions floor"),
    ]
    ctl_centers = []
    for i, (title, sub) in enumerate(controls):
        x = ctl_start + (ctl_w + ctl_gap) * i
        add_box(slide, x, Y, ctl_w, ctl_h, title, sub=sub,
                fill=CTRL_FILL, line=WALMART_BLUE,
                title_size=12, sub_size=9)
        ctl_centers.append(x + ctl_w // 2)
    ctl_top = Y
    ctl_bottom = Y + ctl_h
    Y += ctl_h + Inches(0.14)

    # store -> control trunk (single down arrow)
    add_arrow(slide, store_cx, store_bottom, store_cx, ctl_top,
              weight=1.4)

    # ---------- E/E ENGINE ----------
    ee_w = Inches(8.4)
    ee_x = (SLIDE_W - ee_w) // 2
    ee_h = Inches(0.55)
    add_box(slide, ee_x, Y, ee_w, ee_h,
            "E/E Engine",
            sub="Recall Blend (curated • behavioral • embedding • real-time)  •  "
                "Bandit Controls (Thompson / ε-greedy, profile-aware)",
            fill=SOFT_BLUE, line=WALMART_BLUE,
            title_size=12, sub_size=9)
    ee_top = Y
    ee_bottom = Y + ee_h
    ee_cx = ee_x + ee_w // 2
    Y += ee_h + Inches(0.14)

    # control boxes -> E/E
    for cx in ctl_centers:
        add_arrow(slide, cx, ctl_bottom, ee_cx, ee_top, weight=1.0)

    # ---------- ACTIVATION SURFACES ----------
    lbl("P13N ACTIVATION SURFACES")
    surfaces = ["PAC Page", "Cart Page", "Item Page",
                "Homepage Modules", "PDP Carousels", "Search Hooks"]
    n = len(surfaces)
    s_gap = Inches(0.12)
    surf_w = (CANVAS_W - s_gap * (n - 1)) // n
    surf_h = Inches(0.45)
    surf_centers = []
    for i, name in enumerate(surfaces):
        x = LEFT + (surf_w + s_gap) * i
        add_box(slide, x, Y, surf_w, surf_h, name,
                fill=SURFACE_FILL, line=SURFACE_LINE,
                title_size=11)
        surf_centers.append(x + surf_w // 2)
    surf_top = Y
    surf_bottom = Y + surf_h
    Y += surf_h + Inches(0.18)

    for cx in surf_centers:
        add_arrow(slide, ee_cx, ee_bottom, cx, surf_top, weight=0.9)

    # ---------- TELEMETRY ROW (decom | telemetry | upstream feedback) ----------
    fb_h = Inches(0.65)
    side_w = Inches(3.9)
    tele_w = Inches(3.6)
    fb_gap = Inches(0.3)
    fb_total = side_w * 2 + tele_w + fb_gap * 2
    fb_start = (SLIDE_W - fb_total) // 2

    decom_x = fb_start
    tele_x = fb_start + side_w + fb_gap
    upstream_x = tele_x + tele_w + fb_gap

    add_box(slide, decom_x, Y, side_w, fb_h,
            "Decommission Loop  [‘370]",
            sub="deactivates non-performing items",
            fill=FEEDBACK_FILL, line=FEEDBACK_LINE,
            title_size=11, sub_size=9)
    add_box(slide, tele_x, Y, tele_w, fb_h,
            "Telemetry / KPI",
            sub="impressions • CTR • conversion • GMV • lift",
            fill=SOFT_BLUE, line=WALMART_BLUE,
            title_size=12, sub_size=9)
    add_box(slide, upstream_x, Y, side_w, fb_h,
            "Upstream Feedback Service",
            sub="good-item promotions  •  bad-item reports → list owners",
            fill=FEEDBACK_FILL, line=FEEDBACK_LINE,
            title_size=11, sub_size=9)

    tele_top = Y
    tele_bottom = Y + fb_h
    tele_cx = tele_x + tele_w // 2
    decom_right = decom_x + side_w
    upstream_left = upstream_x

    # surfaces -> telemetry
    add_arrow(slide, surf_centers[len(surf_centers) // 2],
              surf_bottom, tele_cx, tele_top, weight=1.2)

    # telemetry <-> decom (left, head pointing left)
    add_arrow(slide, tele_x, tele_top + fb_h // 2,
              decom_right, tele_top + fb_h // 2, weight=1.0)
    # telemetry -> upstream (right)
    add_arrow(slide, tele_x + tele_w, tele_top + fb_h // 2,
              upstream_left, tele_top + fb_h // 2, weight=1.0)

    Y += fb_h + Inches(0.18)

    # ---------- FEEDBACK LOOP CALLOUT (dashed pill) ----------
    loop_w = Inches(11.5)
    loop_h = Inches(0.42)
    loop_x = (SLIDE_W - loop_w) // 2
    add_box(slide, loop_x, Y, loop_w, loop_h,
            "↻ Feedback loop:  Decommission Loop → Item Store    |    "
            "Upstream Feedback → Item Injection Service",
            fill=LOOP_BG, line=WALMART_BLUE, dashed=True,
            title_size=10.5, color=WALMART_BLUE)
    Y += loop_h + Inches(0.05)

    # ---------- FOOTER ----------
    foot = slide.shapes.add_textbox(LEFT, Y, CANVAS_W, Inches(0.3))
    ft = foot.text_frame
    ft.margin_left = Inches(0)
    ft.margin_top = Inches(0)
    p = ft.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    runs = [
        ("Solid arrows", True),
        (" = data flow.   ", False),
        ("Dashed blue", True),
        (" = feedback loop.   Config resolution precedence: ", False),
        ("surface > purpose > global", True),
        (".", False),
    ]
    for i, (text, bold) in enumerate(runs):
        r = p.add_run() if i > 0 else p.add_run()
        r.text = text
        r.font.size = Pt(9)
        r.font.bold = bold
        r.font.color.rgb = MUTED
        r.font.name = "Calibri"

    prs.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
