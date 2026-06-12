"""Generate PRD_new.docx with a summary architecture diagram (PIL-rendered PNG)."""
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
DIAGRAM_PATH = os.path.join(OUT_DIR, "prd_architecture.png")
DOCX_PATH = os.path.join(OUT_DIR, "PRD_new.docx")


# ---------- Build the diagram ----------
W, H = 1800, 2200
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def font(sz, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, sz)
            except Exception:
                pass
    return ImageFont.load_default()

F_TITLE = font(48, bold=True)
F_PILLAR = font(28, bold=True)
F_BOX = font(24, bold=True)
F_SMALL = font(20)
F_TINY = font(18)

# Palette
NAVY = (28, 47, 92)
BLUE = (52, 110, 196)
TEAL = (38, 166, 154)
ORANGE = (242, 140, 40)
PURPLE = (123, 84, 191)
RED = (220, 80, 80)
GREEN = (76, 175, 80)
LIGHT_BG = (245, 248, 252)
GREY = (110, 110, 110)
LIGHT_GREY = (220, 226, 235)

def rbox(xy, fill, outline=NAVY, radius=22, width=3):
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def cbox(x, y, w, h, fill, title, lines=None, title_color="white", text_color=(40,40,40)):
    rbox((x, y, x+w, y+h), fill=fill, outline=NAVY, radius=18)
    # Title bar
    d.rounded_rectangle((x, y, x+w, y+58), radius=18, fill=NAVY)
    d.rectangle((x, y+30, x+w, y+58), fill=NAVY)
    tw = d.textlength(title, font=F_BOX)
    d.text((x + (w-tw)/2, y+14), title, fill=title_color, font=F_BOX)
    if lines:
        ty = y + 78
        for ln in lines:
            d.text((x+18, ty), "• " + ln, fill=text_color, font=F_SMALL)
            ty += 30

def arrow(x1, y1, x2, y2, color=NAVY, width=4):
    d.line((x1, y1, x2, y2), fill=color, width=width)
    # arrow head
    import math
    ang = math.atan2(y2-y1, x2-x1)
    L = 18
    for a in (ang+2.6, ang-2.6):
        d.line((x2, y2, x2 - L*math.cos(a), y2 - L*math.sin(a)), fill=color, width=width)

# ----- Title -----
title = "Item Injection & Tier-Based EE Framework"
sub = "Cold-Start Discovery for P13N Surfaces  —  PRD Summary"
tw = d.textlength(title, font=F_TITLE)
d.text(((W-tw)/2, 40), title, fill=NAVY, font=F_TITLE)
sw = d.textlength(sub, font=F_PILLAR)
d.text(((W-sw)/2, 110), sub, fill=GREY, font=F_PILLAR)
d.line((80, 170, W-80, 170), fill=LIGHT_GREY, width=3)

# ----- Row 1: Injection Sources (Pillar A) -----
y0 = 200
d.text((90, y0), "Pillar A  —  Injection Sources", fill=BLUE, font=F_PILLAR)
src_y = y0 + 50
src_h = 200
src_w = 520
gap = 30
cbox(90,            src_y, src_w, src_h, (235,244,255),
     "Merchant Shelves",
     ["Curated collections", "Summer / Festival / Trending", "Manually maintained"])
cbox(90+src_w+gap,  src_y, src_w, src_h, (235,244,255),
     "Excel / CSV Upload",
     ["SKU lists, campaigns", "Start / end dates", "Optional boost level"])
cbox(90+2*(src_w+gap), src_y, src_w, src_h, (235,244,255),
     "Analytics / DS / ENG",
     ["High-margin, overstock", "New launches, trends", "Automated feeds"])

# ----- Source Registry layer -----
reg_y = src_y + src_h + 60
cbox(90, reg_y, W-180, 110, (255, 245, 225),
     "Source Registry & Validation",
     None)
d.text((130, reg_y+72), "Metadata • Existence checks • Duplicates • Expiry • Inventory • Priority arbitration",
       fill=(80,80,80), font=F_SMALL)

# arrows from sources to registry
for i in range(3):
    cx = 90 + src_w/2 + i*(src_w+gap)
    arrow(cx, src_y+src_h, cx, reg_y, color=BLUE)

# ----- Pillar C — Control Panel (right rail) -----
cp_x = W - 470
cp_y = reg_y + 150
cbox(cp_x, cp_y, 380, 540, (245, 235, 255),
     "Pillar C  —  Control Panel",
     ["Activation mapping",
      "Global / local threshold",
      "Impression budget",
      "Boost duration",
      "Boost intensity",
      "Self-serve UI",
      "Approval workflow",
      "Simulation preview",
      "Rollback / kill switch"])

# ----- Pillar B — Activation Engine -----
act_y = reg_y + 150
cbox(90, act_y, W - 180 - 470 - 40, 220, (225, 245, 240),
     "Pillar B  —  Activation Engine (Surface × Module)",
     ["Surfaces: HP • Shop • Deals • PDP • Cart • Post-ATC • Thank-You",
      "Modules: Seasonal • Similar Items • Complementary • Trending • FBT",
      "Placement: fixed slot • % injection • dynamic insertion",
      "Eligibility filters: geo, cohort, device, inventory, category"])

# registry -> activation
arrow(90 + (W-180-470-40)/2, reg_y+110, 90 + (W-180-470-40)/2, act_y, color=ORANGE, width=5)
# control panel -> activation (config feed)
arrow(cp_x, cp_y+270, 90 + (W-180-470-40), act_y+110, color=PURPLE, width=4)

# ----- Pillar D — EE Decision Engine -----
ee_y = act_y + 280
cbox(90, ee_y, W-180, 320, (255, 240, 235),
     "Pillar D  —  Tier-Based Exploration & Exploitation Engine",
     None)

# Tier sub-boxes
tier_y = ee_y + 80
tier_w = 510
tier_h = 200
gap2 = 25
cbox(115,                    tier_y, tier_w, tier_h, (255,255,255),
     "Tier 1  —  Aggressive",
     ["New launches, campaigns", "High boost, fast exposure", "Rapid learning"])
cbox(115+tier_w+gap2,        tier_y, tier_w, tier_h, (255,255,255),
     "Tier 2  —  Moderate",
     ["Medium-confidence items", "Balanced EE", "Controlled exposure"])
cbox(115+2*(tier_w+gap2),    tier_y, tier_w, tier_h, (255,255,255),
     "Tier 3  —  Conservative",
     ["Long-tail inventory", "Minimal budget", "Strict fail-fast"])

# activation -> ee
arrow((90 + W-180-470-40)/2 + 90, act_y+220, (90 + W-180)/2 + 0, ee_y, color=ORANGE, width=5)

# ----- Graduation / Heuristics caption -----
cap_y = ee_y + 330 + 10
d.text((110, cap_y),
       "Early heuristics → pause • boost • graduate    |    Graduation → organic ranking pipeline",
       fill=NAVY, font=F_SMALL)

# ----- Serving Layer -----
serve_y = cap_y + 50
cbox(90, serve_y, W-180, 100, (235, 250, 235),
     "Recommendation Serving Layer",
     None)
d.text((130, serve_y+62), "Injects boosted items into live ranking responses across all P13N surfaces",
       fill=(60,60,60), font=F_SMALL)

arrow(W/2, ee_y+320, W/2, serve_y, color=GREEN, width=5)

# ----- Pillar E — Metrics / Dashboard -----
dash_y = serve_y + 130
cbox(90, dash_y, W-180, 170, (235, 240, 255),
     "Pillar E  —  Metrics Pipeline & Dashboard",
     ["Source • Item • Surface drilldowns    |    CTR • CVR • Revenue • Diversity • Graduation",
      "Near real-time (<15 min)    |    Alerts: CTR drop, overexposure, budget exhaustion",
      "Statuses: Exploring • Graduated • Paused • Suppressed • Expired"])

arrow(W/2, serve_y+100, W/2, dash_y, color=BLUE, width=5)

# feedback loop back to EE
d.line((W-110, dash_y+85, W-60, dash_y+85), fill=RED, width=4)
d.line((W-60, dash_y+85, W-60, ee_y+160), fill=RED, width=4)
d.line((W-60, ee_y+160, W-110, ee_y+160), fill=RED, width=4)
arrow(W-110, ee_y+160, W-130, ee_y+160, color=RED, width=4)
d.text((W-360, ee_y+125), "feedback loop", fill=RED, font=F_TINY)

img.save(DIAGRAM_PATH, "PNG")
print(f"diagram -> {DIAGRAM_PATH}")


# ---------- Build the DOCX ----------
doc = Document()

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)

def H(text, level=1, color=NAVY):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(*color)
    return h

def P(text, bold=False, italic=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold; r.italic = italic
    r.font.size = Pt(size)
    return p

def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")

# --- Cover ---
title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title_p.add_run("Item Injection & Tier-Based EE Framework")
r.bold = True; r.font.size = Pt(26); r.font.color.rgb = RGBColor(*NAVY)

sub_p = doc.add_paragraph()
sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub_p.add_run("PRD Summary  •  Cold-Start Discovery for Personalization Surfaces")
r.italic = True; r.font.size = Pt(13); r.font.color.rgb = RGBColor(*GREY)

doc.add_paragraph()

# --- Diagram ---
H("Architecture at a Glance", level=1)
pic_p = doc.add_paragraph()
pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
pic_p.add_run().add_picture(DIAGRAM_PATH, width=Inches(6.7))

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = cap.add_run("Figure 1  —  End-to-end injection, activation, EE, serving and observability pipeline")
r.italic = True; r.font.size = Pt(9); r.font.color.rgb = RGBColor(*GREY)

doc.add_page_break()

# --- Executive Summary ---
H("1. Executive Summary", level=1)
P("Current recommender systems rely on historical engagement, which creates a cold-start problem "
  "for new launches, seasonal inventory, merchant campaigns, and long-tail catalog. This initiative "
  "introduces a configurable framework to inject curated items into P13N surfaces, apply systematic "
  "Exploration & Exploitation (EE), and provide operational controls and observability.")

P("The system balances:", bold=True)
bullets([
    "Merchant / business priorities",
    "Algorithmic learning speed",
    "User engagement quality",
    "Fair exposure for cold-start inventory",
])

# --- Problem ---
H("2. Problem Statement", level=1)
bullets([
    "Cold-start bias — new items lack impressions/clicks to enter candidate pools",
    "No scalable framework for seasonal, trending, campaign, or overstock promotion",
    "Lack of controlled exploration — either over-exposure (CTR loss) or under-exposure (no learning)",
    "Operational complexity — activation needs engineering, manual config, one-off scripts",
])

# --- Goals ---
H("3. Goals & Non-Goals", level=1)
P("Primary goals", bold=True)
bullets([
    "Systematic item injection across recommendation systems",
    "Reusable activation mechanisms across P13N surfaces",
    "Configurable EE controls",
    "Improved discoverability of cold-start and seasonal inventory",
    "Reduced operational dependency on engineering",
])
P("Out of scope (V1)", bold=True)
bullets([
    "Rebuilding ranking or retrieval systems",
    "Sponsored ads / real-time bidding platform",
    "ML model retraining pipelines",
    "Fully autonomous campaign optimization",
])

# --- Five Pillars table ---
H("4. The Five Pillars", level=1)
pillars = [
    ("A", "Item Injection Framework",
     "Unified registry of sources: merchant shelves, CSV uploads, analytics/DS/ENG feeds. Handles validation, refresh, priority."),
    ("B", "Activation Surfaces Framework",
     "Maps sources to surface × module (HP, Shop, PDP, Cart, etc.) with placement rules, conflict resolution, eligibility filters."),
    ("C", "Control Panel & Configuration",
     "Self-serve UI for activation mapping, EE thresholds, boost duration / intensity, approvals, simulation, rollback."),
    ("D", "Tier-Based EE Strategy",
     "Three exploration tiers (Aggressive / Moderate / Conservative) with dynamic budget, early heuristics, automated graduation."),
    ("E", "Dashboard & Observability",
     "Source / item / surface drilldowns, near real-time metrics, alerting, graduation statuses, export & BI integration."),
]
tbl = doc.add_table(rows=1, cols=3)
tbl.style = "Light Grid Accent 1"
hdr = tbl.rows[0].cells
hdr[0].text = "Pillar"; hdr[1].text = "Name"; hdr[2].text = "What it does"
for p, name, desc in pillars:
    row = tbl.add_row().cells
    row[0].text = p; row[1].text = name; row[2].text = desc

# --- EE detail ---
H("5. Tier-Based EE — Key Heuristics", level=1)
ee_tbl = doc.add_table(rows=1, cols=2)
ee_tbl.style = "Light Grid Accent 1"
ee_tbl.rows[0].cells[0].text = "Condition"
ee_tbl.rows[0].cells[1].text = "Action"
ee_rules = [
    ("No clicks in first 100 impressions", "Reduce boost"),
    ("CTR below threshold after 200 impressions", "Pause injection"),
    ("Strong CTR in first 50 impressions", "Increase exposure"),
    ("Strong conversion rate sustained", "Graduate to organic"),
]
for c, a in ee_rules:
    r = ee_tbl.add_row().cells
    r[0].text = c; r[1].text = a

# --- Personas ---
H("6. Personas", level=1)
per = doc.add_table(rows=1, cols=2); per.style = "Light Grid Accent 1"
per.rows[0].cells[0].text = "Persona"; per.rows[0].cells[1].text = "Primary Use Case"
for p, u in [
    ("Merchant", "Promote seasonal / campaign inventory"),
    ("Category Manager", "Improve assortment discovery"),
    ("Data Science", "Run exploration experiments"),
    ("Engineering", "Configure pipelines & guardrails"),
    ("Product", "Measure recommendation freshness"),
]:
    row = per.add_row().cells
    row[0].text = p; row[1].text = u

# --- Success metrics ---
H("7. Success Metrics", level=1)
P("Business", bold=True)
bullets(["Incremental revenue from injected items", "Merchant adoption", "Campaign activation speed", "Seasonal sell-through"])
P("Recommendation quality", bold=True)
bullets(["Catalog coverage", "Diversity", "New item discovery rate", "Organic graduation rate"])
P("EE efficiency", bold=True)
bullets(["Time-to-learn", "Impression efficiency", "Exploration ROI", "Fail-fast efficiency"])

# --- Risks ---
H("8. Risks & Mitigations", level=1)
rsk = doc.add_table(rows=1, cols=2); rsk.style = "Light Grid Accent 1"
rsk.rows[0].cells[0].text = "Risk"; rsk.rows[0].cells[1].text = "Mitigation"
for r_, m_ in [
    ("Recommendation quality degradation", "Traffic caps + guardrails"),
    ("Overexposure fatigue", "EE thresholds"),
    ("Merchant abuse", "Approval workflows"),
    ("Conflicting injections", "Arbitration framework"),
    ("Operational complexity", "Unified control plane"),
]:
    row = rsk.add_row().cells
    row[0].text = r_; row[1].text = m_

# --- Roadmap ---
H("9. MVP Roadmap", level=1)
P("Phase 1", bold=True)
bullets(["Shelf + CSV ingestion", "HP + PDP surfaces", "Simple boost logic", "Impression thresholds", "Basic dashboard"])
P("Phase 2", bold=True)
bullets(["Tiered EE", "Dynamic learning heuristics", "Automated graduation", "Cross-surface orchestration"])
P("Phase 3", bold=True)
bullets(["RL-based optimization", "Real-time adaptation", "Predictive exploration allocation"])

# --- Open questions ---
H("10. Open Questions", level=1)
bullets([
    "Should EE budgets be allocated globally or per surface?",
    "How should conflicting boosts be merged?",
    "Should merchants directly control boost strength?",
    "What are acceptable CTR degradation guardrails?",
    "How should paid vs organic injected inventory coexist?",
    "Should graduation be permanent or time-bound?",
])

doc.save(DOCX_PATH)
print(f"docx -> {DOCX_PATH}")
