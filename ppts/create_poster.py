"""
CIR Poster - built ON TOP of Capstone Poster Template 1
Colors and layout taken directly from the template.
Target size: 40" wide x 27" tall (landscape, per assignment).
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from lxml import etree
import copy, re

# ── Template color palette (extracted from Capstone Poster Template 1-1.pptx) ─
BG        = RGBColor(0xD5, 0xCB, 0xD8)   # slide background (light lavender)
BORDER    = RGBColor(0x92, 0x74, 0xA0)   # column border lines
SEC_HDR   = RGBColor(0x75, 0x58, 0x82)   # section header rounded-rect fill
SEC_TXT   = RGBColor(0xEC, 0xE6, 0xEE)   # section header text (near-white)
BODY      = RGBColor(0x42, 0x31, 0x49)   # body text (dark purple)
DARK_ACC  = RGBColor(0x65, 0x4C, 0x70)   # darker accent purple
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
GREEN_OK  = RGBColor(0x21, 0x6C, 0x37)   # for check marks / good results
RED_WRN   = RGBColor(0x9E, 0x2A, 0x2A)   # for warnings

# ── Helpers ──────────────────────────────────────────────────────────────────

def set_bg(slide, color):
    """Force a solid background fill on the slide."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, L, T, W, H, fill=None, border=None, border_w=Pt(1.5), radius=False):
    """Add a rectangle (or rounded rectangle) shape."""
    shape_type = 5 if radius else 1   # 5=rounded rect, 1=rect
    shp = slide.shapes.add_shape(
        shape_type, Inches(L), Inches(T), Inches(W), Inches(H)
    )
    if fill:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border:
        shp.line.color.rgb = border
        shp.line.width = border_w
    else:
        shp.line.fill.background()
    return shp


def add_section_hdr(slide, L, T, W, H, title, fs=15):
    """Purple rounded-rectangle section header matching the template style."""
    shp = add_rect(slide, L, T, W, H, fill=SEC_HDR, radius=True)
    tf = shp.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    r.font.size = Pt(fs); r.font.bold = True; r.font.color.rgb = SEC_TXT
    return shp


def add_textbox(slide, L, T, W, H, text='', fs=11, bold=False,
                color=BODY, align=PP_ALIGN.LEFT, italic=False):
    tb = slide.shapes.add_textbox(Inches(L), Inches(T), Inches(W), Inches(H))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(fs); r.font.bold = bold
    r.font.color.rgb = color; r.font.italic = italic
    return tb


def add_body(slide, L, T, W, H, lines, default_fs=10.5):
    """
    Add a multiline text body. Each line is either:
      - a plain string  → BODY color, default_fs
      - (str, bold, color, size)  → custom
    """
    tb = slide.shapes.add_textbox(Inches(L), Inches(T), Inches(W), Inches(H))
    tf = tb.text_frame; tf.word_wrap = True
    first = True
    for line in lines:
        if isinstance(line, str):
            txt, bold, color, fs = line, False, BODY, default_fs
        else:
            txt  = line[0]
            bold = line[1] if len(line) > 1 else False
            color= line[2] if len(line) > 2 else BODY
            fs   = line[3] if len(line) > 3 else default_fs
        if first:
            p = tf.paragraphs[0]; first = False
        else:
            p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = txt; r.font.bold = bold
        r.font.size = Pt(fs); r.font.color.rgb = color
    return tb


def add_col_bg(slide, L, T, W, H):
    """Transparent rectangle with template border - matches column placeholders."""
    add_rect(slide, L, T, W, H, fill=None, border=BORDER, border_w=Pt(2.0))


def add_bar(slide, L, T, W, H, fill_color):
    """Solid filled bar for bar chart."""
    shp = slide.shapes.add_shape(1, Inches(L), Inches(T), Inches(W), Inches(H))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill_color
    shp.line.fill.background()
    return shp


def add_table_row(slide, L, T, cols_w, row_h, cells, fill, text_color=BODY, fs=10, bold_first=False):
    """Draw a row of the results table manually."""
    x = L
    for i, (cell_text, cw) in enumerate(zip(cells, cols_w)):
        shp = slide.shapes.add_shape(1, Inches(x), Inches(T), Inches(cw), Inches(row_h))
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
        shp.line.color.rgb = BORDER; shp.line.width = Pt(0.75)
        tf = shp.text_frame; tf.word_wrap = False
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = cell_text
        r.font.size = Pt(fs)
        r.font.bold = (i == 0 and bold_first) or (text_color == SEC_TXT)
        r.font.color.rgb = text_color
        x += cw


# ── Main ─────────────────────────────────────────────────────────────────────

def build():
    # Load the template (inherits its slide master / theme fonts)
    prs = Presentation('ppts/Capstone Poster Template 1-1.pptx')

    # Resize to 40" x 27" landscape (per assignment)
    prs.slide_width  = Inches(40)
    prs.slide_height = Inches(27)

    # Remove the sample slide and add a fresh blank slide from the same master
    blank_layout = prs.slide_layouts[6]   # truly blank
    slide = prs.slides.add_slide(blank_layout)

    # Delete the original sample slide (index 0)
    xml_slides = prs.slides._sldIdLst
    sample_ref = xml_slides[0]
    xml_slides.remove(sample_ref)

    # ── Background ──────────────────────────────────────────────────────────
    set_bg(slide, BG)

    # ── HEADER ──────────────────────────────────────────────────────────────
    # Template has no separate header rect - title sits directly on the BG.
    # We add a slightly darker top stripe to anchor the title (template style).
    add_rect(slide, 0, 0, 40, 0.22, fill=DARK_ACC)   # thin top bar

    # Title
    add_textbox(slide, 0.40, 0.22, 39.2, 1.50,
                'Multimodal Composed Image Retrieval for E-Commerce',
                fs=46, bold=True, color=BODY, align=PP_ALIGN.CENTER)

    # Subtitle + course
    add_textbox(slide, 0.40, 1.62, 39.2, 0.72,
                'CS6180 - Foundations of Generative AI  |  Spring 2026  |  Northeastern University',
                fs=20, color=DARK_ACC, align=PP_ALIGN.CENTER, italic=True)

    # Team names
    add_textbox(slide, 0.40, 2.24, 39.2, 0.60,
                'Sai Ritish Reddy Musku   |   Chandan Gowda Keelara Shivanna   |   Aatmaj Amol Salunke',
                fs=18, bold=True, color=BODY, align=PP_ALIGN.CENTER)

    # Divider line (template uses a border line under sections)
    add_rect(slide, 0, 2.90, 40, 0.06, fill=SEC_HDR)

    # ── COLUMN GEOMETRY ─────────────────────────────────────────────────────
    # Derived from template proportions (24"x18" → 40"x27")
    # Template left col ≈ 27.8% wide, middle ≈ 39.0%, right ≈ 29.3%
    M  = 0.30          # outer margin
    G  = 0.24          # gap between columns
    CY = 3.05          # columns start Y
    CH = 23.55         # column height
    TW = 40 - 2*M - 2*G   # total usable width = 38.92"

    CW = [TW * 0.278, TW * 0.390, TW * 0.298]   # col widths ≈ 10.82, 15.18, 11.60 (but force = rest)
    # Recalculate so they fill exactly
    CW[2] = TW - CW[0] - CW[1]
    CX = [M, M + CW[0] + G, M + CW[0] + G + CW[1] + G]

    # Column background borders (matching template style)
    for i in range(3):
        add_col_bg(slide, CX[i], CY, CW[i], CH)

    # ── COLUMN 1: INTRO, DATASET, PROGRESS ──────────────────────────────────
    cx, cw = CX[0], CW[0]
    pad = 0.18          # inner horizontal padding
    y   = CY + 0.22

    # 1. Introduction
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.62, '1.  Introduction & Problem Statement')
    y += 0.72

    add_body(slide, cx+pad, y, cw-pad*2, 3.80, [
        ('What is Composed Image Retrieval (CIR)?', True, DARK_ACC, 11.5),
        '',
        ('Given a reference product image + a natural language modification '
         '(e.g. "make it red", "shorter sleeves"), retrieve the most relevant '
         'product from a catalog.', False, BODY, 10.5),
        '',
        ('Why It Matters', True, DARK_ACC, 11.5),
        '',
        ('> Shoppers cannot always find exact products with text or image alone.', False, BODY, 10.5),
        ('> CIR bridges both modalities for richer, intent-driven retrieval.',     False, BODY, 10.5),
        ('> High commercial value: fashion, furniture, home decor.',               False, BODY, 10.5),
        '',
        ('Our Goal', True, DARK_ACC, 11.5),
        '',
        ('Systematically compare three VLM-based CIR architectures across '
         'accuracy, latency, and scalability on a real fashion benchmark.',        False, BODY, 10.5),
    ], default_fs=10.5)
    y += 3.90

    # 2. Dataset
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.62, '2.  Dataset: Fashion-IQ')
    y += 0.72

    add_body(slide, cx+pad, y, cw-pad*2, 4.10, [
        ('Fashion-IQ  (Wu et al., CVPR 2021)', True, DARK_ACC, 11.5),
        '',
        ('> ~42,000 Amazon fashion product images',              False, BODY, 10.5),
        ('> 3 categories: Dress | Shirt | Toptee',              False, BODY, 10.5),
        ('> Natural language modification pairs per query',      False, BODY, 10.5),
        ('> Standard train / validation splits',                 False, BODY, 10.5),
        '',
        ('Evaluation Metrics', True, DARK_ACC, 11.5),
        '',
        ('> Recall@10, Recall@50  (primary metric)',            False, BODY, 10.5),
        ('> NDCG@50, Mean Reciprocal Rank (MRR)',               False, BODY, 10.5),
        ('> Per-category breakdowns + query latency',           False, BODY, 10.5),
        ('> Bootstrap 95% confidence intervals',                False, BODY, 10.5),
        '',
        ('FAISS Index', True, DARK_ACC, 11.5),
        '',
        ('Flat-IP index over CLIP ViT-H-14 embeddings of all catalog '
         'images (~25 min build time on RTX 4060 GPU).',        False, BODY, 10.5),
    ], default_fs=10.5)
    y += 4.20

    # 3. Current Progress
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.62, '3.  Current Progress')
    y += 0.72

    add_body(slide, cx+pad, y, cw-pad*2, 3.60, [
        ('[DONE] All 3 pipelines implemented & evaluated',       True,  GREEN_OK, 10.5),
        ('[DONE] FAISS index built on full Fashion-IQ split',    True,  GREEN_OK, 10.5),
        ('[DONE] Quantitative evaluation complete (R@10 / R@50)',True,  GREEN_OK, 10.5),
        ('[DONE] 6 Jupyter analysis notebooks created',          True,  GREEN_OK, 10.5),
        ('[DONE] Gradio interactive demo app built',             True,  GREEN_OK, 10.5),
        ('[DONE] Comparative charts & per-category analysis',    True,  GREEN_OK, 10.5),
        '',
        ('Team Contributions', True, DARK_ACC, 11.5),
        '',
        ('Sai Ritish   - Approaches 2 & 3 (VLM pipelines)',     False, BODY, 10.5),
        ('Chandan      - Approach 1, FAISS index, evaluation',   False, BODY, 10.5),
        ('Aatmaj       - Demo app, notebooks, integration',      False, BODY, 10.5),
    ], default_fs=10.5)
    y += 3.70

    # 4. Hardware
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.62, '4.  Hardware & Stack')
    y += 0.72

    remaining = CY + CH - 0.20 - y
    add_body(slide, cx+pad, y, cw-pad*2, remaining, [
        ('GPU:    NVIDIA RTX 4060  (8 GB VRAM)',                False, BODY, 10.5),
        ('RAM:    16 GB  |  OS: Windows 11',                    False, BODY, 10.5),
        ('Models: 4-bit NF4 quantization (bitsandbytes)',       False, BODY, 10.5),
        '',
        ('Model           VRAM',                                True,  DARK_ACC, 10.5),
        ('CLIP ViT-H-14   ~2 GB   (encoder)',                   False, BODY, 10.5),
        ('Qwen2.5-VL-3B   ~2 GB   (VLM reranker/captioner)',    False, BODY, 10.5),
        ('Qwen2.5-3B      ~2 GB   (LLM text modifier)',         False, BODY, 10.5),
    ], default_fs=10.5)

    # ── COLUMN 2: METHODS & PIPELINES ────────────────────────────────────────
    cx, cw = CX[1], CW[1]
    y = CY + 0.22

    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.62, '5.  Methods & Pipelines')
    y += 0.80

    # ---- Approach 1 sub-header
    a1 = add_rect(slide, cx+pad, y, cw-pad*2, 0.55, fill=DARK_ACC, radius=True)
    tf = a1.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = 'Approach 1 - CLIP Embedding Fusion  (Baseline)'
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = SEC_TXT
    y += 0.65

    add_body(slide, cx+pad, y, cw-pad*2, 1.80, [
        ('Encode the reference image and modification text independently with CLIP ViT-H-14. '
         'Combine via weighted average (best alpha=0.3, text-heavy). '
         'Retrieve nearest neighbors from FAISS index.', False, BODY, 10.5),
        '',
        ('Fusion strategies tested:', True, DARK_ACC, 10.5),
        ('  Weighted avg (alpha=0.2-0.3)  <-- BEST',           True,  GREEN_OK, 10.5),
        ('  Arithmetic addition',                               False, BODY,     10.5),
        ('  Element-wise product  <-- ineffective',             False, RED_WRN,  10.5),
        ('  Concat + PCA          <-- ineffective',             False, RED_WRN,  10.5),
    ], default_fs=10.5)
    y += 1.88

    # Pipeline diagram - Approach 1 (two rows: image path + text path)
    bw = 2.08; bh = 0.55; gap = 0.22
    bx = cx + pad + 0.10

    # Row 1: image path
    boxes_img = [
        ('Ref Image',    RGBColor(0x2C, 0x7B, 0xB6)),
        ('CLIP Encoder', SEC_HDR),
        ('Image Embed',  RGBColor(0x48, 0x8A, 0xC0)),
        ('Weighted Avg\nalpha=0.3',  RGBColor(0xB5, 0x7A, 0x00)),
        ('FAISS Index',  GREEN_OK),
        ('Top-K Results',RGBColor(0x21, 0x6C, 0x37)),
    ]
    # Row 2: text path (3 boxes, aligned under first 3 of row 1)
    boxes_txt = [
        ('Mod Text',    RGBColor(0x9E, 0x2A, 0x2A)),
        ('CLIP Encoder', SEC_HDR),
        ('Text Embed',  RGBColor(0xB5, 0x45, 0x45)),
    ]

    for i, (lbl, clr) in enumerate(boxes_img):
        shp = slide.shapes.add_shape(1,
            Inches(bx + i*(bw+gap)), Inches(y), Inches(bw), Inches(bh))
        shp.fill.solid(); shp.fill.fore_color.rgb = clr
        shp.line.fill.background()
        tf = shp.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = lbl
        r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = SEC_TXT
        if i < len(boxes_img)-1:
            arr = slide.shapes.add_shape(13,  # right arrow
                Inches(bx + i*(bw+gap)+bw+0.02), Inches(y+bh/2-0.12),
                Inches(gap-0.04), Inches(0.24))
            arr.fill.solid(); arr.fill.fore_color.rgb = BORDER
            arr.line.fill.background()

    y2 = y + bh + 0.26
    for i, (lbl, clr) in enumerate(boxes_txt):
        shp = slide.shapes.add_shape(1,
            Inches(bx + i*(bw+gap)), Inches(y2), Inches(bw), Inches(bh))
        shp.fill.solid(); shp.fill.fore_color.rgb = clr
        shp.line.fill.background()
        tf = shp.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = lbl
        r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = SEC_TXT
        if i < len(boxes_txt)-1:
            arr = slide.shapes.add_shape(13,
                Inches(bx + i*(bw+gap)+bw+0.02), Inches(y2+bh/2-0.12),
                Inches(gap-0.04), Inches(0.24))
            arr.fill.solid(); arr.fill.fore_color.rgb = BORDER
            arr.line.fill.background()

    # Up arrow from Text Embed to Weighted Avg
    idx_text_embed = 2
    ax = bx + idx_text_embed*(bw+gap) + bw/2 - 0.12
    arr_up = slide.shapes.add_shape(36,  # down arrow shape (pointing down)
        Inches(ax), Inches(y+bh+0.02), Inches(0.24), Inches(0.22))
    arr_up.fill.solid(); arr_up.fill.fore_color.rgb = BORDER
    arr_up.line.fill.background()

    y = y2 + bh + 0.45

    # ---- Approach 2
    a2 = add_rect(slide, cx+pad, y, cw-pad*2, 0.55, fill=SEC_HDR, radius=True)
    tf = a2.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = 'Approach 2 - VLM Reranking  (Qwen2.5-VL-3B)'
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = SEC_TXT
    y += 0.65

    add_body(slide, cx+pad, y, cw-pad*2, 1.62, [
        ('Retrieve top-K candidates with Approach 1. Present each candidate alongside '
         'the reference image and modification text to Qwen2.5-VL-3B. '
         'VLM scores each on a 1-5 relevance scale; re-rank by score.', False, BODY, 10.5),
        '',
        ('[!] Latency ~110s/query  (10,000x slower than Approach 1)',   True, RED_WRN, 10.5),
        ('[+] Best absolute R@10 accuracy across all three approaches.', True, GREEN_OK, 10.5),
    ], default_fs=10.5)
    y += 1.70

    # Approach 2 pipeline
    boxes2 = [
        ('Top-K from\nApproach 1', RGBColor(0x48, 0x8A, 0xC0)),
        ('Qwen2.5-VL\n3B (4-bit)', SEC_HDR),
        ('Score\n(1-5 scale)',     RGBColor(0x75, 0x58, 0x82)),
        ('Reranked\nResults',      GREEN_OK),
    ]
    bw2 = (cw - pad*2 - 0.20 - gap*3) / 4
    bx2 = cx + pad + 0.10
    for i, (lbl, clr) in enumerate(boxes2):
        shp = slide.shapes.add_shape(1,
            Inches(bx2 + i*(bw2+gap)), Inches(y), Inches(bw2), Inches(bh))
        shp.fill.solid(); shp.fill.fore_color.rgb = clr
        shp.line.fill.background()
        tf = shp.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = lbl
        r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = SEC_TXT
        if i < len(boxes2)-1:
            arr = slide.shapes.add_shape(13,
                Inches(bx2 + i*(bw2+gap)+bw2+0.02), Inches(y+bh/2-0.12),
                Inches(gap-0.04), Inches(0.24))
            arr.fill.solid(); arr.fill.fore_color.rgb = BORDER
            arr.line.fill.background()
    y += bh + 0.45

    # ---- Approach 3
    a3 = add_rect(slide, cx+pad, y, cw-pad*2, 0.55, fill=DARK_ACC, radius=True)
    tf = a3.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = 'Approach 3 - Textual Inversion  (CIReVL-style)'
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = SEC_TXT
    y += 0.65

    add_body(slide, cx+pad, y, cw-pad*2, 1.72, [
        ('Use Qwen2.5-VL-3B to generate a detailed caption of the reference image. '
         'Apply the user modification with Qwen2.5-3B LLM to produce a modified text query. '
         'Retrieve products with CLIP text embeddings only (no image query).', False, BODY, 10.5),
        '',
        ('[!] Visual info lost during caption step -> lowest R@10 (0.147 avg).', True, RED_WRN, 10.5),
        ('[!] Latency ~65s/query.',                                              True, RED_WRN, 10.5),
    ], default_fs=10.5)
    y += 1.80

    # Approach 3 pipeline
    boxes3 = [
        ('Ref Image',          RGBColor(0x9E, 0x2A, 0x2A)),
        ('Qwen VLM\nCaptioner',SEC_HDR),
        ('Caption +\nMod Text',RGBColor(0x75, 0x58, 0x82)),
        ('Qwen LLM\nModifier', DARK_ACC),
        ('CLIP Text\nRetrieval',GREEN_OK),
    ]
    bw3 = (cw - pad*2 - 0.20 - gap*4) / 5
    bx3 = cx + pad + 0.10
    for i, (lbl, clr) in enumerate(boxes3):
        shp = slide.shapes.add_shape(1,
            Inches(bx3 + i*(bw3+gap)), Inches(y), Inches(bw3), Inches(bh))
        shp.fill.solid(); shp.fill.fore_color.rgb = clr
        shp.line.fill.background()
        tf = shp.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = lbl
        r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = SEC_TXT
        if i < len(boxes3)-1:
            arr = slide.shapes.add_shape(13,
                Inches(bx3 + i*(bw3+gap)+bw3+0.02), Inches(y+bh/2-0.12),
                Inches(gap-0.04), Inches(0.24))
            arr.fill.solid(); arr.fill.fore_color.rgb = BORDER
            arr.line.fill.background()
    y += bh + 0.55

    # ---- Approach Comparison Table (key insight box)
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.55,
                    '6.  Architecture Comparison Summary', fs=13)
    y += 0.65

    remaining_mid = CY + CH - 0.20 - y
    add_body(slide, cx+pad, y, cw-pad*2, remaining_mid, [
        ('Component       Approach 1         Approach 2         Approach 3',
         True, DARK_ACC, 10.5),
        ('',),
        ('Base model      CLIP ViT-H-14      CLIP + Qwen VLM    CLIP + Qwen VLM+LLM',
         False, BODY, 10.5),
        ('Query type      Image+Text emb.    Image+Text emb.    Text only (caption)',
         False, BODY, 10.5),
        ('Reranking        No                 VLM (1-5 score)    N/A',
         False, BODY, 10.5),
        ('Latency/query   ~0.5 s             ~110 s             ~65 s',
         False, BODY, 10.5),
        ('Avg R@10        0.276              0.303 (best)       0.147 (lowest)',
         False, BODY, 10.5),
        ('Production fit  Excellent          Poor (too slow)    Fair',
         False, BODY, 10.5),
        ('',),
        ('Key Insight: Approach 2 gives the best accuracy (+10% over Approach 1) '
         'but at a 10,000x latency cost. For production, Approach 1 is the clear winner.',
         True, DARK_ACC, 10.5),
    ], default_fs=10.5)

    # ── COLUMN 3: RESULTS & FUTURE WORK ──────────────────────────────────────
    cx, cw = CX[2], CW[2]
    y = CY + 0.22

    # Results header
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.62,
                    '7.  Quantitative Results  (R@10)')
    y += 0.72

    # Results table
    cols_w = [cw*0.36, cw*0.16, cw*0.16, cw*0.18, cw*0.14]
    hdr_cells = ['Approach', 'Dress', 'Shirt', 'Toptee', 'Avg']
    add_table_row(slide, cx+pad, y, cols_w, 0.55,
                  hdr_cells, SEC_HDR, SEC_TXT, fs=10.5, bold_first=True)
    y += 0.55

    rows = [
        (['1. Emb. Fusion', '0.201', '0.289', '0.339', '0.276'],
         RGBColor(0xE8, 0xE0, 0xEC)),
        (['2. VLM Rerank',  '0.220', '0.320', '0.370', '0.303'],
         RGBColor(0xC8, 0xE6, 0xC9)),   # green tint = best
        (['3. Text. Inv.',  '0.140', '0.120', '0.180', '0.147'],
         RGBColor(0xF5, 0xDF, 0xDF)),   # red tint = worst
    ]
    for cells, row_fill in rows:
        add_table_row(slide, cx+pad, y, cols_w, 0.52,
                      cells, row_fill, BODY, fs=10.5)
        y += 0.52

    # Latency note
    add_body(slide, cx+pad, y+0.08, cw-pad*2, 0.42, [
        ('Latency: Approach 1 ~0.5s | Approach 2 ~110s | Approach 3 ~65s',
         False, DARK_ACC, 9.5),
    ])
    y += 0.55

    # ── Bar Chart ──────────────────────────────────────────────────────────
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.55,
                    '8.  R@10 by Category', fs=13)
    y += 0.65

    chart_bottom = y + 4.40
    chart_h = 4.00
    chart_left = cx + pad + 0.52
    chart_w = cw - pad*2 - 0.62
    max_val = 0.42

    # Chart area background
    add_rect(slide, cx+pad, y, cw-pad*2, chart_h + 0.65,
             fill=RGBColor(0xEE, 0xE8, 0xF2), border=BORDER, border_w=Pt(0.75))

    # Grid lines + Y labels
    for gv in [0.1, 0.2, 0.3, 0.4]:
        gy = chart_bottom - (gv/max_val)*chart_h
        add_rect(slide, chart_left, gy, chart_w, 0.008,
                 fill=RGBColor(0xBB, 0xAA, 0xCC))
        add_textbox(slide, chart_left-0.52, gy-0.16, 0.48, 0.32,
                    f'{gv:.1f}', fs=9, color=BODY, align=PP_ALIGN.RIGHT)

    categories = ['Dress', 'Shirt', 'Toptee']
    vals = [[0.201, 0.289, 0.339],
            [0.220, 0.320, 0.370],
            [0.140, 0.120, 0.180]]
    bar_clrs = [DARK_ACC, GREEN_OK, RED_WRN]
    n_cats = 3; n_bars = 3
    grp_w = chart_w / n_cats
    bar_w = grp_w / (n_bars + 1.2)

    for ci, cat in enumerate(categories):
        gx = chart_left + ci*grp_w + bar_w*0.6
        for ai, (v_list, bcol) in enumerate(zip(vals, bar_clrs)):
            bh_px = (v_list[ci]/max_val)*chart_h
            bx_pos = gx + ai*bar_w
            by_pos = chart_bottom - bh_px
            add_bar(slide, bx_pos, by_pos, bar_w*0.88, bh_px, bcol)
            add_textbox(slide, bx_pos, by_pos-0.26, bar_w*0.88, 0.26,
                        f'{v_list[ci]:.2f}', fs=8.5, color=BODY,
                        align=PP_ALIGN.CENTER)
        add_textbox(slide, chart_left+ci*grp_w, chart_bottom+0.05,
                    grp_w, 0.34, cat, fs=11, bold=True,
                    color=BODY, align=PP_ALIGN.CENTER)

    y = chart_bottom + 0.48

    # Legend
    leg_labels = ['Approach 1', 'Approach 2 (best)', 'Approach 3']
    leg_clrs   = [DARK_ACC, GREEN_OK, RED_WRN]
    lx = cx + pad + 0.10
    for li, (ll, lc) in enumerate(zip(leg_labels, leg_clrs)):
        add_rect(slide, lx, y, 0.30, 0.28, fill=lc)
        add_textbox(slide, lx+0.34, y, (cw-pad*2)/3 - 0.44, 0.30,
                    ll, fs=9.5, color=BODY)
        lx += (cw-pad*2) / 3
    y += 0.48

    # ── Key Findings ─────────────────────────────────────────────────────
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.55,
                    '9.  Key Findings', fs=13)
    y += 0.65

    add_body(slide, cx+pad, y, cw-pad*2, 4.00, [
        ('> Text-heavy fusion (alpha=0.2-0.3) outperforms all other fusion '
         'strategies across all categories.',                        False, BODY,     10.5),
        '',
        ('> VLM Reranking adds +4% R@10 on Toptee but costs 10,000x '
         'higher latency (~110s vs ~0.5s per query).',               False, BODY,     10.5),
        '',
        ('> Textual Inversion loses visual identity in the caption step, '
         'yielding the lowest accuracy (avg R@10 = 0.147).',         False, BODY,     10.5),
        '',
        ('> Element-wise product and Concat+PCA fusion are '
         'ineffective for this retrieval task.',                      False, BODY,     10.5),
        '',
        ('> For production: Approach 1 (Embedding Fusion) is the clear '
         'winner - fast, accurate, and memory-efficient.',            True,  GREEN_OK, 10.5),
    ], default_fs=10.5)
    y += 4.10

    # ── Next Steps ───────────────────────────────────────────────────────
    add_section_hdr(slide, cx+pad, y, cw-pad*2, 0.55,
                    '10.  Next Steps  (1.5 weeks remaining)', fs=12)
    y += 0.65

    remaining_r = CY + CH - 0.28 - y
    add_body(slide, cx+pad, y, cw-pad*2, remaining_r, [
        ('Model Improvements', True, DARK_ACC, 11),
        ('> Fine-tune CLIP on Fashion-IQ for domain-adapted embeddings',     False, BODY, 10.5),
        ('> Evaluate GPT-4o captioning to improve Textual Inversion quality',False, BODY, 10.5),
        ('> Batch VLM scoring to reduce Approach 2 latency',                 False, BODY, 10.5),
        '',
        ('Analysis', True, DARK_ACC, 11),
        ('> Qualitative analysis: error cases and failure modes',            False, BODY, 10.5),
        ('> Ablation on number of reranking candidates K',                   False, BODY, 10.5),
        '',
        ('Deliverables', True, DARK_ACC, 11),
        ('> Final report with full evaluation & visualizations',             False, BODY, 10.5),
        ('> Demo app polish (Gradio)',                                        False, BODY, 10.5),
        ('> GitHub clean-up & documentation',                                 False, BODY, 10.5),
    ], default_fs=10.5)

    # ── Footer ───────────────────────────────────────────────────────────────
    add_rect(slide, 0, 26.72, 40, 0.28, fill=SEC_HDR)
    add_textbox(slide, 0.40, 26.73, 39.2, 0.26,
                'Wu et al. CVPR 2021  |  Karthik et al. (CIReVL) ICLR 2024  |  Liu et al. (DeepFashion) CVPR 2016',
                fs=9, color=SEC_TXT, align=PP_ALIGN.CENTER, italic=True)

    # ── Save ─────────────────────────────────────────────────────────────────
    out = 'ppts/CIR_Poster.pptx'
    prs.save(out)
    print(f'Poster saved -> {out}')
    print(f'Slide size: {prs.slide_width.inches:.0f}" x {prs.slide_height.inches:.0f}"')


if __name__ == '__main__':
    build()
