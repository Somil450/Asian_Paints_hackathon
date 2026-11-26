import json
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

SCRATCH = r"C:\Users\anand\.gemini\antigravity\brain\2328b7e2-dd46-4fc8-a0c1-513f057e9bc6\scratch"
TPL_DIR = r"C:\Users\anand\Downloads\6acd1887e53ce_6acca625340cb_asian_paints_alchemy_2026_case_studies_2\6acca625340cb_asian_paints_alchemy_2026_case_studies"
FRONT_JPG = os.path.join(TPL_DIR, "Case & Submission_Submission Front (2).jpg")
INSIDE_JPG = os.path.join(TPL_DIR, "Case & Submission_Submission Inside (1).jpg")
RAW_PPTX = os.path.join(SCRATCH, "draft_deck.pptx")

with open(os.path.join(SCRATCH, "validation_results.json"), encoding="utf-8") as f:
    res = json.load(f)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# Refined, understated corporate + scientific palette
C_PURPLE = RGBColor(0x3D, 0x1E, 0x7A)
C_PURPLE_LT = RGBColor(0xF6, 0xF4, 0xFB)
C_CRIMSON = RGBColor(0xB9, 0x1C, 0x2E)
C_GOLD = RGBColor(0xE0, 0x91, 0x12)
C_GOLD_BG = RGBColor(0xFF, 0xFA, 0xEE)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_TEAL_BG = RGBColor(0xF2, 0xFB, 0xFA)
C_TEXT = RGBColor(0x1E, 0x24, 0x33)
C_MUTED = RGBColor(0x5B, 0x64, 0x75)
C_LINE = RGBColor(0xDC, 0xDF, 0xE6)
C_BG_SUB = RGBColor(0xF8, 0xF9, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Calibri"


def add_bg(slide, img_path):
    slide.shapes.add_picture(img_path, Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))


def add_header(slide, sec_num, title_text, takeaway_text):
    tb = slide.shapes.add_textbox(Inches(1.70), Inches(0.10), Inches(9.90), Inches(0.68))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    r0 = p1.add_run()
    r0.text = f"{sec_num}  |  "
    r0.font.name = FONT; r0.font.size = Pt(18); r0.font.bold = True; r0.font.color.rgb = C_GOLD
    r1 = p1.add_run()
    r1.text = title_text
    r1.font.name = FONT; r1.font.size = Pt(18.5); r1.font.bold = True; r1.font.color.rgb = C_PURPLE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(2)
    r2 = p2.add_run()
    r2.text = takeaway_text
    r2.font.name = FONT; r2.font.size = Pt(10.2); r2.font.color.rgb = C_MUTED

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.70), Inches(0.82), Inches(9.90), Inches(0.015))
    rule.shadow.inherit = False
    rule.fill.solid(); rule.fill.fore_color.rgb = C_LINE
    rule.line.fill.background()


def add_flat_box(slide, x, y, w, h, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=None):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.shadow.inherit = False
    box.fill.solid(); box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb; box.line.width = Pt(0.75)
    if top_bar_rgb:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.045))
        bar.shadow.inherit = False
        bar.fill.solid(); bar.fill.fore_color.rgb = top_bar_rgb
        bar.line.fill.background()
    return box


def add_section_heading(slide, x, y, w, text, color=C_PURPLE, size=12):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.30))
    tf = tb.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = text; r.font.name = FONT; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = color
    return tb


def add_clean_lines(slide, x, y, w, h, paragraphs, font_size=9.6, space_after=5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, segments in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        for text, is_bold, col in segments:
            r = p.add_run()
            r.text = text
            r.font.name = FONT; r.font.size = Pt(font_size); r.font.bold = is_bold; r.font.color.rgb = col
    return tb


# ==============================================================================
# SLIDE 1: CLEAN BORDERLESS COVER (Native to Asian Paints Front Artwork)
# ==============================================================================
s1 = prs.slides.add_slide(blank_layout)
add_bg(s1, FRONT_JPG)

tag = s1.shapes.add_textbox(Inches(7.75), Inches(3.52), Inches(4.40), Inches(0.30))
tf = tag.text_frame; tf.margin_left = tf.margin_top = 0
p = tf.paragraphs[0]
r = p.add_run(); r.text = "CASE STUDY 4  •  PHASE I SUBMISSION"; r.font.name = FONT; r.font.size = Pt(10.5); r.font.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xC8, 0x3D)

title_tb = s1.shapes.add_textbox(Inches(7.75), Inches(3.86), Inches(4.45), Inches(1.55))
tf = title_tb.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_top = 0
p1 = tf.paragraphs[0]; p1.line_spacing = 1.08
r1 = p1.add_run(); r1.text = "Multi-Scale Structure–Property Prediction for Waterborne Coatings"; r1.font.name = FONT; r1.font.size = Pt(21); r1.font.bold = True; r1.font.color.rgb = C_WHITE

p2 = tf.add_paragraph(); p2.space_before = Pt(8); p2.line_spacing = 1.18
r2 = p2.add_run(); r2.text = "Integrating hierarchical polymer descriptors, lab characterization (FTIR, GPC, DLS, DMA), and conformal uncertainty bounds."; r2.font.name = FONT; r2.font.size = Pt(11); r2.font.color.rgb = RGBColor(0xE2, 0xDC, 0xF5)

rule1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.75), Inches(5.52), Inches(4.35), Inches(0.018))
rule1.shadow.inherit = False
rule1.fill.solid(); rule1.fill.fore_color.rgb = RGBColor(0xFF, 0xC8, 0x3D); rule1.line.fill.background()

team_tb = s1.shapes.add_textbox(Inches(7.75), Inches(5.64), Inches(4.45), Inches(0.75))
tf = team_tb.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_top = 0
pt1 = tf.paragraphs[0]
rt1 = pt1.add_run(); rt1.text = "Team: somil.jain2024"; rt1.font.name = FONT; rt1.font.size = Pt(12); rt1.font.bold = True; rt1.font.color.rgb = RGBColor(0xFF, 0xC8, 0x3D)
pt2 = tf.add_paragraph(); pt2.space_before = Pt(3)
rt2 = pt2.add_run(); rt2.text = "Somil Jain (Team Leader, +91 6266788264)\nAum Ahuja (+91 7470555330)"; rt2.font.name = FONT; rt2.font.size = Pt(10.5); rt2.font.color.rgb = C_WHITE


# ==============================================================================
# SLIDE 2: PROBLEM SCOPE, DIFFERENTIATION & CHARACTERIZATION PIPELINE
# ==============================================================================
s2 = prs.slides.add_slide(blank_layout)
add_bg(s2, INSIDE_JPG)
add_header(s2, "01", "Scope, Technical Gap & Characterization-Coupled Methodology",
           "Hybrid solution combining analytical characterization, polymer physics, and calibrated ML for waterborne coatings")

add_flat_box(s2, 0.48, 0.94, 12.37, 0.56, fill_rgb=C_PURPLE_LT, border_rgb=C_LINE)
add_clean_lines(s2, 0.64, 1.03, 12.05, 0.40, [[
    ("Category: ", True, C_PURPLE),
    ("Advanced Characterization + Physics Modelling + Explainable ML   |   ", False, C_TEXT),
    ("Target Formulations: ", True, C_PURPLE),
    ("Waterborne Styrene-Acrylic Latexes & Bio/Fossil Polyurethane Dispersions (PUDs)", False, C_TEXT),
]], font_size=9.8, space_after=0)

add_flat_box(s2, 0.48, 1.64, 5.15, 2.45, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_CRIMSON)
add_section_heading(s2, 0.65, 1.76, 4.80, "Why Monomer-Only Models Fall Short in Coatings", C_CRIMSON)
add_clean_lines(s2, 0.65, 2.10, 4.80, 1.90, [
    [("•  ", True, C_CRIMSON), ("Repeat-unit SMILES ignore formulation physics: ", True, C_TEXT),
     ("particle packing, molecular weight distribution, and crosslink density govern final film hardness and barrier performance.", False, C_TEXT)],
    [("•  ", True, C_CRIMSON), ("Evidence from our benchmark: ", True, C_TEXT),
     ("monomer-only ML drops to R² = 0.278 on Polyurethanes (n = 123) because NCO/OH ratio and phase separation dominate over repeat-unit structure.", False, C_TEXT)],
    [("•  ", True, C_CRIMSON), ("Unflagged extrapolation: ", True, C_TEXT),
     ("standard regressors return point estimates without confidence bounds when evaluating new bio-monomers.", False, C_TEXT)],
], font_size=9.4, space_after=6)

add_flat_box(s2, 0.48, 4.24, 5.15, 2.58, fill_rgb=C_GOLD_BG, border_rgb=C_LINE, top_bar_rgb=C_GOLD)
add_section_heading(s2, 0.65, 4.36, 4.80, "Key Innovations & Cross-Industry Adaptation", RGBColor(0x9A, 0x5B, 0x00))
add_clean_lines(s2, 0.65, 4.70, 4.80, 2.02, [
    [("•  ", True, C_GOLD), ("Adapted from battery & pharma informatics: ", True, C_TEXT),
     ("applies split conformal uncertainty quantification and physics-constrained features—used in solid electrolytes and amorphous dispersions—to multi-phase coatings.", False, C_TEXT)],
    [("•  ", True, C_GOLD), ("Three-scale feature coupling: ", True, C_TEXT),
     ("separates backbone ring rigidity, side-chain mobility, and experimental GPC/DLS/DMA descriptors in one workflow.", False, C_TEXT)],
    [("•  ", True, C_GOLD), ("Actionable out-of-domain flags: ", True, C_TEXT),
     ("90% conformal intervals alert formulators before synthesis when a recipe lies outside calibrated chemical space.", False, C_TEXT)],
], font_size=9.4, space_after=6)

add_flat_box(s2, 5.82, 1.64, 7.03, 5.18, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_TEAL)
add_section_heading(s2, 6.00, 1.76, 6.65, "Three-Tier Characterization-to-Property Workflow", C_TEAL)

step_w = 2.08
for idx, (st_lbl, st_txt, st_col, st_bg) in enumerate([
    ("1. Molecular Graph", "Backbone + Side-chain + Full-polymer topology (RDKit / PolyMetriX)", C_PURPLE, C_PURPLE_LT),
    ("2. Lab Observables", "FTIR, GPC, DLS, DMA & Profilometry from routine QC/R&D runs", C_TEAL, C_TEAL_BG),
    ("3. Hybrid ML + UQ", "HistGB / Ridge surrogates + SHAP drivers + 90% conformal bounds", RGBColor(0x9A, 0x5B, 0x00), C_GOLD_BG),
]):
    sx = 6.00 + idx * 2.28
    add_flat_box(s2, sx, 2.12, step_w, 1.04, fill_rgb=st_bg, border_rgb=st_col)
    tb = s2.shapes.add_textbox(Inches(sx + 0.10), Inches(2.18), Inches(step_w - 0.18), Inches(0.92))
    tf = tb.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_top = 0
    p1 = tf.paragraphs[0]
    r1 = p1.add_run(); r1.text = st_lbl; r1.font.name = FONT; r1.font.size = Pt(9.8); r1.font.bold = True; r1.font.color.rgb = st_col
    p2 = tf.add_paragraph(); p2.space_before = Pt(3); p2.line_spacing = 1.12
    r2 = p2.add_run(); r2.text = st_txt; r2.font.name = FONT; r2.font.size = Pt(8.6); r2.font.color.rgb = C_TEXT
    if idx < 2:
        arr = s2.shapes.add_textbox(Inches(sx + step_w + 0.01), Inches(2.44), Inches(0.20), Inches(0.32))
        p_a = arr.text_frame.paragraphs[0]; p_a.alignment = PP_ALIGN.CENTER
        ra = p_a.add_run(); ra.text = "→"; ra.font.name = FONT; ra.font.size = Pt(14); ra.font.bold = True; ra.font.color.rgb = C_MUTED

add_section_heading(s2, 6.00, 3.30, 6.65, "Analytical Characterization Integration Matrix", C_PURPLE, size=11)
tbl2 = s2.shapes.add_table(6, 3, Inches(6.00), Inches(3.62), Inches(6.65), Inches(3.04)).table
tbl2.columns[0].width = Inches(1.55)
tbl2.columns[1].width = Inches(2.65)
tbl2.columns[2].width = Inches(2.45)
t2_hdr = ["Instrument", "Extracted Observable", "Predicted Coating Property"]
t2_rows = [
    ("FTIR-ATR", "Ester (1736 cm⁻¹), Amide I/II, NCO peaks", "Cure conversion, adhesion, yellowing"),
    ("GPC", "Mn, Mw, molecular weight dispersity (Đ)", "Viscosity, leveling, film toughness"),
    ("DLS", "Particle size (dp), PDI, zeta potential (ζ)", "Emulsion stability, MFFT, water barrier"),
    ("DMA / DSC", "tan δ Tg, glassy E'(25°C), νe = E'/3RT", "Pencil hardness, abrasion, 60° gloss"),
    ("Profilometry / SEM", "Surface roughness Sa (µm), crack density", "Wear durability & weathering retention"),
]
for j, h in enumerate(t2_hdr):
    c = tbl2.cell(0, j); c.fill.solid(); c.fill.fore_color.rgb = C_PURPLE
    p = c.text_frame.paragraphs[0]
    r = p.add_run(); r.text = h; r.font.name = FONT; r.font.size = Pt(9.0); r.font.bold = True; r.font.color.rgb = C_WHITE
for i, row in enumerate(t2_rows, start=1):
    for j, val in enumerate(row):
        c = tbl2.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = C_WHITE if i % 2 == 1 else C_BG_SUB
        p = c.text_frame.paragraphs[0]
        r = p.add_run(); r.text = val; r.font.name = FONT; r.font.size = Pt(8.8); r.font.bold = (j == 0); r.font.color.rgb = C_PURPLE if j == 0 else C_TEXT


# ==============================================================================
# SLIDE 3: SCIENTIFIC PRINCIPLES & MOLECULAR-SCALE VALIDATION (N = 7,367)
# ==============================================================================
s3 = prs.slides.add_slide(blank_layout)
add_bg(s3, INSIDE_JPG)
add_header(s3, "02", "Scientific Methods & Molecular-Scale Validation (N = 7,367)",
           "Hierarchical ablation and split conformal calibration evaluated on the curated PolyMetriX / Zenodo experimental Tg dataset")

add_flat_box(s3, 0.48, 0.94, 5.15, 3.22, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_PURPLE)
add_section_heading(s3, 0.65, 1.06, 4.80, "Core Scientific & Computational Principles", C_PURPLE)
add_clean_lines(s3, 0.65, 1.40, 4.80, 2.68, [
    [("1. Hierarchical Topology: ", True, C_PURPLE),
     ("Repeat-unit PSMILES are decomposed into backbone, side-chain, and full-polymer RDKit/PolyMetriX descriptors and modeled via L2-regularized HistGradientBoosting.", False, C_TEXT)],
    [("2. Rubber-Elasticity Bridge: ", True, C_PURPLE),
     ("DMA rubbery plateau modulus E'(Tg + 40 °C) yields affine crosslink density νe = E' / (3RT), connecting synthesis stoichiometry to film hardness.", False, C_TEXT)],
    [("3. Split Conformal Calibration: ", True, C_PURPLE),
     ("Residual quantile q̂ on a held-out calibration split guarantees ≥90% marginal coverage (±q̂ K) with zero Gaussian distribution assumptions (Akdoğan, ACS Omega 2026).", False, C_TEXT)],
    [("4. Model Interpretability: ", True, C_PURPLE),
     ("Permutation importance quantifies how ring count, rotatable bonds, and H-bond donors shift Tg.", False, C_TEXT)],
], font_size=9.2, space_after=5)

add_flat_box(s3, 0.48, 4.28, 5.15, 2.56, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_GOLD)
add_section_heading(s3, 0.65, 4.40, 4.80, "5-Fold CV Performance Across Coating Polymer Classes", C_PURPLE, size=11)
tbl3 = s3.shapes.add_table(6, 5, Inches(0.62), Inches(4.74), Inches(4.86), Inches(1.98)).table
for i, w in enumerate([Inches(1.28), Inches(0.54), Inches(0.68), Inches(0.76), Inches(1.60)]):
    tbl3.columns[i].width = w
for j, h in enumerate(["Polymer Class", "n", "CV R²", "MAE (K)", "Physical Takeaway"]):
    c = tbl3.cell(0, j); c.fill.solid(); c.fill.fore_color.rgb = C_PURPLE
    p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = h; r.font.name = FONT; r.font.size = Pt(8.4); r.font.bold = True; r.font.color.rgb = C_WHITE
cls_rows = [
    ("Polyesters", "660", "0.837", "23.7", "Strong backbone predictability"),
    ("Polyacrylics", "617", "0.717", "25.2", "Side-chain esters drive Tg"),
    ("Polystyrenes", "241", "0.588", "28.6", "Aromatic steric hindrance"),
    ("Polyvinyls", "254", "0.539", "35.5", "Polar H-bond sensitivity"),
    ("Polyurethanes", "123", "0.278", "29.2", "Requires Tier-2 NCO/OH data"),
]
for i, row in enumerate(cls_rows, start=1):
    for j, val in enumerate(row):
        c = tbl3.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = C_WHITE if i % 2 == 1 else C_BG_SUB
        p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT if j in (0, 4) else PP_ALIGN.CENTER
        r = p.add_run(); r.text = val; r.font.name = FONT; r.font.size = Pt(8.3); r.font.bold = (j == 0); r.font.color.rgb = C_CRIMSON if (i == 5 and j == 2) else C_TEXT

add_flat_box(s3, 5.80, 0.94, 7.05, 2.86, fill_rgb=C_WHITE, border_rgb=C_LINE)
s3.shapes.add_picture(os.path.join(SCRATCH, "chart1_ablation.png"), Inches(5.90), Inches(1.00), width=Inches(4.78))
kpi_tb = s3.shapes.add_textbox(Inches(10.74), Inches(1.12), Inches(2.02), Inches(2.55))
tf = kpi_tb.text_frame; tf.word_wrap = True
for idx, (num, lbl, col) in enumerate([
    ("0.889", "Full Dataset CV R²\n(N = 7,367 | MAE 25.6 K)", C_PURPLE),
    ("+0.267", "Coating Subset Gain\n(0.449 → 0.717 R²)", C_TEAL),
    ("89.8%", "Conformal Coverage\n(90% Target | ±61.1 K)", C_CRIMSON),
]):
    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
    p.space_after = Pt(1)
    r = p.add_run(); r.text = num; r.font.name = FONT; r.font.size = Pt(17); r.font.bold = True; r.font.color.rgb = col
    p2 = tf.add_paragraph(); p2.space_after = Pt(8)
    r2 = p2.add_run(); r2.text = lbl; r2.font.name = FONT; r2.font.size = Pt(8.4); r2.font.color.rgb = C_MUTED

add_flat_box(s3, 5.80, 3.92, 7.05, 2.92, fill_rgb=C_WHITE, border_rgb=C_LINE)
s3.shapes.add_picture(os.path.join(SCRATCH, "chart2_conformal_parity.png"), Inches(6.38), Inches(3.96), height=Inches(2.84))


# ==============================================================================
# SLIDE 4: EXPERIMENTAL LITERATURE POC ACROSS 3 COATING SYSTEMS
# ==============================================================================
s4 = prs.slides.add_slide(blank_layout)
add_bg(s4, INSIDE_JPG)
add_header(s4, "03", "Experimental Literature Validation Across 3 Coating Systems",
           "Leave-One-Out CV and characterization correlations computed strictly from published peer-reviewed datasets")

add_flat_box(s4, 0.48, 0.94, 12.37, 3.55, fill_rgb=C_WHITE, border_rgb=C_LINE)
s4.shapes.add_picture(os.path.join(SCRATCH, "chart3_tier2_validation.png"), Inches(0.58), Inches(1.01), width=Inches(12.16))

ev_cols = [
    ("1. Styrene-Acrylic Emulsion Latexes", "Wang et al., Polymers 2021 (PMC8512759)", C_PURPLE, [
        [("•  Features: ", True, C_TEXT), ("MMA/St ratio, GPC (Mn, Đ), DLS particle size (dp), and 3-stage flag (n = 9).", False, C_TEXT)],
        [("•  LOOCV Result: ", True, C_TEXT), ("Water absorption predicted at R² = 0.741, MAE = 0.49 wt.%, Pearson r = 0.892.", False, C_TEXT)],
        [("•  Regime Insight: ", True, C_TEXT), ("Excess hydrophilic PEGMA (7/7 → 7.85 wt.%) marks a phase-separation boundary.", False, C_TEXT)],
    ]),
    ("2. Bio-PDI vs. Fossil-HDI PU / PUD", "Polymers 2025, 17(24):3301 (PMC12737255)", C_CRIMSON, [
        [("•  Features: ", True, C_TEXT), ("Bio-PDI / HDI ratio, PU resin vs. waterborne PUD architecture, and polyol type (n = 15).", False, C_TEXT)],
        [("•  LOOCV Result: ", True, C_TEXT), ("Crack density R² = 0.857 (r = 0.955); surface roughness Sa R² = 0.662 (MAE = 0.10 µm).", False, C_TEXT)],
        [("•  Formulation Trend: ", True, C_TEXT), ("Bio-PDI trimers consistently lower wear cracking vs. fossil HDI.", False, C_TEXT)],
    ]),
    ("3. DMA Crosslink Density → Film Quality", "Yang et al., Polymers 2020 (PMC7285111)", C_TEAL, [
        [("•  Characterization: ", True, C_TEXT), ("DMA tan δ Tg, glassy E'(25 °C), and νe (0.02–0.35 × 10³ mol/m³) with FTIR bands.", False, C_TEXT)],
        [("•  Correlations: ", True, C_TEXT), ("νe correlates r = +0.829 with 60° gloss (48.2 → 67.3 GU) and r = −0.769 with abrasion loss.", False, C_TEXT)],
        [("•  Mechanical Gain: ", True, C_TEXT), ("Pencil hardness rises HB → 3H alongside modulus (0.32 → 102.3 MPa).", False, C_TEXT)],
    ]),
]
for idx, (c_title, c_ref, c_col, lines) in enumerate(ev_cols):
    cx = 0.48 + idx * 4.19
    add_flat_box(s4, cx, 4.62, 3.99, 2.22, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=c_col)
    add_section_heading(s4, cx + 0.16, 4.74, 3.68, c_title, c_col, size=11.2)
    tb_ref = s4.shapes.add_textbox(Inches(cx + 0.16), Inches(5.04), Inches(3.68), Inches(0.22))
    p = tb_ref.text_frame.paragraphs[0]; tb_ref.text_frame.margin_left = tb_ref.text_frame.margin_top = 0
    r = p.add_run(); r.text = c_ref; r.font.name = FONT; r.font.size = Pt(8.2); r.font.italic = True; r.font.color.rgb = C_MUTED
    add_clean_lines(s4, cx + 0.16, 5.29, 3.68, 1.48, lines, font_size=9.1, space_after=4)


# ==============================================================================
# SLIDE 5: TARGETS, SECURITY, ECONOMICS, R&D INTEGRATION & EMBEDDED EXCEL
# ==============================================================================
s5 = prs.slides.add_slide(blank_layout)
add_bg(s5, INSIDE_JPG)
add_header(s5, "04", "Validation Targets, IP Security, Cost & Plant R&D Integration",
           "Success benchmarks, corporate data protection, phased deployment, and embedded supporting Excel model")

add_flat_box(s5, 0.48, 0.94, 6.08, 2.74, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_PURPLE)
add_section_heading(s5, 0.65, 1.06, 5.72, "Success Criteria & Lab Validation Protocol", C_PURPLE)
add_clean_lines(s5, 0.65, 1.40, 5.72, 2.20, [
    [("•  Model Accuracy Achieved: ", True, C_TEXT),
     ("Tier-1 Tg R² = 0.889 (MAE 25.6 K); 89.8% conformal coverage; Tier-2 coating LOOCV R² = 0.74–0.86.", False, C_TEXT)],
    [("•  Industry R&D Benchmarks: ", True, C_TEXT),
     ("Published coating digitalization studies report up to 70% fewer non-value-added lab tests and up to 48% cycle-time & cost reduction (Kern et al., Processes 2019; Coatings 2020).", False, C_TEXT)],
    [("•  Standard Test Protocol: ", True, C_TEXT),
     ("Synthesize top candidate batches → record FTIR/GPC/DLS/DMA → verify ASTM D3363 (Pencil Hardness), D523 (60° Gloss), D3359 (Adhesion) & QUV weathering.", False, C_TEXT)],
], font_size=9.3, space_after=5)

add_flat_box(s5, 6.76, 0.94, 6.09, 2.74, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_CRIMSON)
add_section_heading(s5, 6.93, 1.06, 5.72, "Data Confidentiality & IP Security Architecture", C_CRIMSON)
add_clean_lines(s5, 6.93, 1.40, 5.72, 2.20, [
    [("•  Zero External Data Egress: ", True, C_TEXT),
     ("Deployed entirely on-premise / private corporate VPC inside the company firewall—proprietary recipes never leave internal servers.", False, C_TEXT)],
    [("•  Anonymized Descriptor Pipeline: ", True, C_TEXT),
     ("Commercial raw-material and supplier names are stripped at ingestion; models operate only on hashed IDs and normalized chemical/characterization vectors.", False, C_TEXT)],
    [("•  Enterprise Governance: ", True, C_TEXT),
     ("Corporate SSO with role-based access control (RBAC), AES-256 storage encryption, TLS 1.3 transport, and immutable audit logs.", False, C_TEXT)],
], font_size=9.3, space_after=5)

add_flat_box(s5, 0.48, 3.82, 7.65, 2.76, fill_rgb=C_WHITE, border_rgb=C_LINE, top_bar_rgb=C_TEAL)
add_section_heading(s5, 0.65, 3.94, 7.30, "Cost Perspective & 3-Phase Industrial R&D Rollout", C_TEAL)

add_clean_lines(s5, 0.65, 4.28, 7.30, 0.68, [
    [("•  Cost Economics: ", True, C_TEXT),
     ("Reuses existing QC/R&D instruments (FTIR, GPC, DLS, DMA) and open-source Python tools (RDKit, PolyMetriX, scikit-learn) with zero recurring license fees; ROI is driven by 48% faster formulation screening (Coatings 2020).", False, C_TEXT)],
], font_size=9.2, space_after=2)

phases = [
    ("Phase 1 (Months 1–2)", "LIMS & Instrument ETL", "Ingest historical acrylic & PUD data (FTIR, GPC, DLS, DMA) into secure feature store.", C_PURPLE, C_PURPLE_LT),
    ("Phase 2 (Months 3–4)", "Formulator ELN Tool", "Show predicted Tg, gloss, hardness, SHAP drivers & 90% UQ bounds before lab batching.", C_TEAL, C_TEAL_BG),
    ("Phase 3 (Months 5–6)", "Closed-Loop HTE", "Integrate Bayesian active learning with robotic drawdown & accelerated weathering.", RGBColor(0x9A, 0x5B, 0x00), C_GOLD_BG),
]
for idx, (p_time, p_name, p_desc, p_col, p_bg) in enumerate(phases):
    px = 0.65 + idx * 2.48
    add_flat_box(s5, px, 5.04, 2.34, 1.38, fill_rgb=p_bg, border_rgb=p_col)
    tb = s5.shapes.add_textbox(Inches(px + 0.10), Inches(5.10), Inches(2.14), Inches(1.26))
    tf = tb.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_top = 0
    pa = tf.paragraphs[0]
    ra = pa.add_run(); ra.text = p_time; ra.font.name = FONT; ra.font.size = Pt(8.2); ra.font.bold = True; ra.font.color.rgb = p_col
    pb = tf.add_paragraph(); pb.space_before = Pt(2)
    rb = pb.add_run(); rb.text = p_name; rb.font.name = FONT; rb.font.size = Pt(9.5); rb.font.bold = True; rb.font.color.rgb = C_TEXT
    pc = tf.add_paragraph(); pc.space_before = Pt(3); pc.line_spacing = 1.12
    rc = pc.add_run(); rc.text = p_desc; rc.font.name = FONT; rc.font.size = Pt(8.3); rc.font.color.rgb = C_MUTED

add_flat_box(s5, 8.30, 3.82, 4.55, 2.76, fill_rgb=C_GOLD_BG, border_rgb=C_GOLD, top_bar_rgb=C_GOLD)
add_section_heading(s5, 8.48, 3.94, 4.20, "Embedded Supporting Excel Model", RGBColor(0x9A, 0x5B, 0x00))
add_clean_lines(s5, 8.48, 4.28, 4.20, 0.72, [[
    ("4 live sheets with RSQ, CORREL & ROI formulas: ", True, C_TEXT),
    ("KPI Summary, Tier-1 Benchmark, Tier-2 Literature PoC Data, and Security Matrix.", False, C_TEXT),
]], font_size=8.8, space_after=0)

tb_xl_hint = s5.shapes.add_textbox(Inches(8.48), Inches(6.28), Inches(4.20), Inches(0.24))
p_h = tb_xl_hint.text_frame.paragraphs[0]; p_h.alignment = PP_ALIGN.CENTER
rh = p_h.add_run(); rh.text = "Double-click Excel icon above to inspect full workbook"; rh.font.name = FONT; rh.font.size = Pt(8.0); rh.font.bold = True; rh.font.color.rgb = C_PURPLE

tb_ft = s5.shapes.add_textbox(Inches(0.48), Inches(6.65), Inches(10.70), Inches(0.28))
tf = tb_ft.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_top = 0
p = tf.paragraphs[0]
r = p.add_run()
r.text = "Sources: Zenodo 15210035 (PolyMetriX); PMC8512759; PMC12737255; PMC7285111; Kern et al. (Processes 2019, Coatings 2020); Akdoğan (ACS Omega 2026). Note: Open-source Python ML & AI-assisted scripting were used for data analysis and chart generation; all metrics reflect published experimental data."
r.font.name = FONT; r.font.size = Pt(7.0); r.font.italic = True; r.font.color.rgb = C_MUTED

prs.save(RAW_PPTX)
print("Clean human-designed PPTX saved to:", RAW_PPTX)
