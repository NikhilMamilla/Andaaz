"""Build docs/deck/Andaaz-deck.pptx: 10 visible slides + 1 hidden references slide.

Style: docs/PPT-STYLE.md (Swiss editorial). Run:  .venv/Scripts/python.exe docs/deck/build_deck.py
The script ends with an audit (text fit, bounds, palette, orange count, font floor, slide count)
and exits non-zero if anything fails.
"""
import os
import sys

from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/mnt/project-files/andaaz-deck/Andaaz-final-deck.pptx"

IVORY, CHAR, GREY, HAIR = "F3EFE6", "151515", "7A756B", "C9C3B6"
ORANGE, ONDARK, DRULE = "E8572A", "A9A398", "3A3935"
PALETTE = {IVORY, CHAR, GREY, HAIR, ORANGE, ONDARK, DRULE}
SANS, MONO = "Arial", "Courier New"
SW, SH = 13.333, 7.5
L, R = 0.6, 12.733          # outer margins
CW = R - L                  # content width
TOTAL = 12

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def rgb(h):
    return RGBColor.from_string(h)


def _nostyle(shape):
    # python-pptx shapes carry a theme <p:style> (blue line, possible shadow); drop it
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def new_slide(bg=IVORY):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(bg)
    return s


def text(s, x, y, w, h, paras, size=12, color=CHAR, bold=False, font=SANS,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None, line=None, after=0):
    """paras: str ('\n' = new paragraph) or list of paragraphs; a paragraph is a str
    or a list of runs; a run is a str or (str, {size,color,bold,font,spacing})."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = paras.split("\n")
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line:
            p.line_spacing = line
        if after and i < len(paras) - 1:
            p.space_after = Pt(after)
        runs = [para] if isinstance(para, (str, tuple)) else para
        for run in runs:
            t, o = (run, {}) if isinstance(run, str) else run
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.color.rgb = rgb(o.get("color", color))
            sp = o.get("spacing", spacing)
            if sp:
                r._r.get_or_add_rPr().set("spc", str(sp))
    return tb


def mono(s, x, y, w, t, color=GREY, size=10, align=PP_ALIGN.LEFT, upper=True, h=None):
    return text(s, x, y, w, h or size * 1.25 / 72 + 0.03, t.upper() if upper else t,
                size=size, color=color, font=MONO, align=align, spacing=100)


def line(s, x1, y1, x2, y2, color=HAIR, width=0.75, dash=False, arrow=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    _nostyle(c)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    if arrow:
        _arrowhead(c)
    return c


def _arrowhead(shape):
    ln = shape.line._get_or_add_ln()
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")


def hline(s, x1, x2, y, color=HAIR, width=0.75):
    return line(s, x1, y, x2, y, color, width)


def vline(s, x, y1, y2, color=HAIR, width=0.75):
    return line(s, x, y1, x, y2, color, width)


def rect(s, x, y, w, h, fill=None, outline=None, width=0.75):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    _nostyle(r)
    if fill:
        r.fill.solid()
        r.fill.fore_color.rgb = rgb(fill)
    else:
        r.fill.background()
    if outline:
        r.line.color.rgb = rgb(outline)
        r.line.width = Pt(width)
    else:
        r.line.fill.background()
    return r


def path(s, pts, color=ORANGE, width=1.25, dash=True, arrow=True):
    """Open polyline as one freeform shape (counts as one orange element)."""
    # freeform local coordinates are integers, so build in milli-inches
    pts = [(round(x * 1000), round(y * 1000)) for x, y in pts]
    fb = s.shapes.build_freeform(pts[0][0], pts[0][1], scale=Inches(1) / 1000)
    fb.add_line_segments(pts[1:], close=False)
    f = fb.convert_to_shape()
    _nostyle(f)
    f.fill.background()
    f.line.color.rgb = rgb(color)
    f.line.width = Pt(width)
    if dash:
        f.line.dash_style = MSO_LINE.DASH
    if arrow:
        _arrowhead(f)
    return f


def header(s, label):
    mono(s, L, 0.28, 7, label, CHAR)
    mono(s, R - 5, 0.28, 5, "Andaaz / Team Andaaz", GREY, align=PP_ALIGN.RIGHT)
    hline(s, L, R, 0.62, CHAR, 0.75)


def title(s, t):
    text(s, L, 0.8, CW, 0.8, t, size=34, bold=True)


def footer(s, sources, page):
    hline(s, L, R, 6.82, HAIR, 0.75)
    text(s, L, 6.9, 10.2, 0.25, "Sources: " + sources, size=12, color=GREY)
    mono(s, R - 2, 6.9, 2, page, GREY, align=PP_ALIGN.RIGHT)


def content_slide(n, label, ttl, sources):
    s = new_slide()
    header(s, label)
    title(s, ttl)
    footer(s, sources, f"{n:02d} / {TOTAL}")
    return s


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t


def fade(s):
    el = s._element
    trans = etree.Element(qn("p:transition"), spd="med")
    etree.SubElement(trans, qn("p:fade"))
    anchor = el.find(qn("p:clrMapOvr"))
    (anchor if anchor is not None else el.find(qn("p:cSld"))).addnext(trans)



IMG = "/mnt/project-files/andaaz-deck/img/"
SRC_NOTES = [sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
             for sl in Presentation("/mnt/project-files/andaaz-deck/source-content-deck.pptx").slides]


def N(s, i):
    notes(s, SRC_NOTES[i - 1])


def code(s, x, y, w, h, lines, color=IVORY, size=12):
    text(s, x, y, w, h, lines, size=size, color=color, font=MONO)


def pic(s, name, x, y, w):
    from PIL import Image
    iw, ih = Image.open(IMG + name).size
    h = w * ih / iw
    rect(s, x - 0.02, y - 0.02, w + 0.04, h + 0.04, outline=HAIR)
    s.shapes.add_picture(IMG + name, Inches(x), Inches(y), Inches(w), Inches(h))
    return h


def pending(s, x, y, w, h, label, sub=None, size=10):
    """Clearly labelled pending box: solid charcoal, per the blocked-state component."""
    rect(s, x, y, w, h, fill=CHAR)
    mono(s, x + 0.2, y + 0.2, w - 0.4, "Pending", ORANGE)
    text(s, x + 0.2, y + 0.55, w - 0.4, h - 0.7, label, size=14, bold=True, color=IVORY)


def arrow(s, x1, y1, x2, y2, color=CHAR):
    line(s, x1, y1, x2, y2, color, 1.0, arrow=True)


def node(s, x, y, w, h, t, kind="out"):
    if kind == "dark":
        rect(s, x, y, w, h, fill=CHAR)
        text(s, x + 0.1, y, w - 0.2, h, t, size=12, bold=True, color=IVORY, anchor=MSO_ANCHOR.MIDDLE)
    else:
        rect(s, x, y, w, h, outline=ORANGE if kind == "key" else CHAR, width=1.5 if kind == "key" else 0.75)
        text(s, x + 0.1, y, w - 0.2, h, t, size=12, bold=True, anchor=MSO_ANCHOR.MIDDLE)


# ================================================================ 01 cover
s = new_slide(CHAR)
mono(s, L, 0.28, 8, "Team Andaaz / AWS x WeMakeDevs Winter Hacks", ONDARK)
mono(s, R - 3, 0.28, 3, "December 2026", ONDARK, align=PP_ALIGN.RIGHT)
hline(s, L, R, 0.62, DRULE)
text(s, L, 1.05, 7.8, 2.2, [[("Andaaz", {}), (".", {"color": ORANGE})]], size=130, bold=True, color=IVORY)
mono(s, L, 3.55, 6, "an · daaz  /  noun", ONDARK, size=14, upper=False)
text(s, L, 3.95, 7.2, 0.95, "Estimate; the measure of a cook's hand.", size=26, bold=True, color=IVORY)
text(s, L, 4.6, 7.2, 0.3, "Hindi and Urdu, said of anything done by feel.", size=14, color=ONDARK)
vline(s, 8.6, 1.3, 5.4, DRULE)
mono(s, 9.0, 1.35, 3.7, "What it does", ONDARK)
text(s, 9.0, 1.7, 3.733, 2.6, "Turns a phone video of an elder cooking into a written recipe. Every step is tied to its second. Every vague measure stays honest.",
     size=17, color=IVORY)
text(s, 9.0, 4.45, 3.733, 0.6, "Grandma doesn't measure.\nAndaaz does.", size=14, bold=True, color=ONDARK)
hline(s, L, R, 5.85, DRULE)
for i, (name, role) in enumerate([("Nikhil Mamilla", "Contracts, infra, backend"), ("Mukundh Dubasi", "Frontend, demo"),
                                  ("Built on AWS", "One SAM stack, ap-south-1"), ("Four languages", "te-IN, hi-IN, ta-IN, en-IN"),
                                  ("Winter Hacks 2026", "AWS x WeMakeDevs")]):
    x = L + i * 2.45
    text(s, x, 6.0, 2.3, 0.25, name, size=14, bold=True, color=IVORY)
    text(s, x, 6.3, 2.3, 0.45, role, size=12, color=ONDARK)
N(s, 1)

# ================================================================ 02 problem
s = content_slide(2, "01 — Problem", "Ammamma's recipe has no grams in it",
                  "contracts/sample-recipe.json (Telugu line), contracts/SPEC.md (Hindi phrase). Examples, not survey data.")
for i, (lab, quote, gloss) in enumerate([("Clipping 01 — Telugu, sample recipe", "“బెల్లం ఒక గిన్నె”", "Jaggery, one bowl. Which bowl?"),
                                         ("Clipping 02 — Hindi", "“Thoda sa namak.”", "A little salt. How little?")]):
    y = 1.85 + i * 1.5
    mono(s, L, y, 7.4, lab)
    text(s, L, y + 0.28, 7.6, 0.55, quote, size=28, bold=True)
    text(s, L, y + 0.9, 7.6, 0.3, gloss, size=14, color=GREY)
    hline(s, L, 8.2, y + 1.3)
text(s, L, 4.95, 7.6, 1.3, "Written down, they become invented grams or vanish. Andaaz keeps her words and an honest range.", size=20, bold=True)
vline(s, 8.45, 1.85, 6.5)
mono(s, 8.75, 1.85, 4, "Fig. A — Her hand, the second she says it")
rect(s, 8.75, 2.3, 3.98, 2.6, fill=CHAR)
mono(s, 8.95, 2.5, 3.5, "Pending", ORANGE)
text(s, 8.95, 2.9, 3.6, 1.8, "Frame from the real clip: pending (AWS account verification)", size=16, bold=True, color=IVORY)
text(s, 8.75, 5.1, 3.98, 1.2, "The real clip has not been filmed and run yet; this frame fills in from results.json.", size=14, color=GREY)
N(s, 2)

# ================================================================ 03 why
s = content_slide(3, "02 — Why Andaaz", "Five judging criteria, five things we built",
                  "infra/template.yaml, backend/src, frontend/src/pages, demo/script.md; prior work refs 1–2.")
for x, t_ in [(L, "Criterion"), (2.9, "What we built"), (7.7, "Evidence")]:
    mono(s, x, 1.8, 3, t_)
hline(s, L, R, 2.1, CHAR, 1.25)
rows = [("Idea and impact", "Her recipe, in her words, with honest ranges", "Vague phrase → range → one calibration per cook. Prior work is English and skips amounts [1, 2]."),
        ("Built on AWS", "One SAM stack, 7 AWS services in the data path", "S3, API Gateway, Lambda, Step Functions, Transcribe, Bedrock, DynamoDB."),
        ("Design and usability", "Tap an ingredient, the video jumps to that second", "5 screens on phone and laptop; “Measure it” is one tap (slide 08)."),
        ("Execution", "8 live API routes; failures end cleanly", "13-state machine with a Catch on every task (slides 06, 10)."),
        ("Demo", "A 2:50 story that never waits on a live run", "demo/script.md, with a seeded recipe as fallback (slide 11).")]
for i, (c_, b_, e_) in enumerate(rows):
    y = 2.2 + i * 0.88
    mono(s, L, y + 0.05, 2.2, c_, ORANGE if i == 3 else GREY, h=0.5)
    text(s, 2.9, y, 4.5, 0.8, b_, size=15, bold=True)
    text(s, 7.7, y, 5.0, 0.8, e_, size=14, color=GREY)
    if i < 4:
        hline(s, L, R, y + 0.8)
N(s, 3)

# ================================================================ 04 worked example
s = content_slide(4, "03 — Worked example", "One ingredient, from her words to grams",
                  "contracts/sample-recipe.json; backend/src/build_recipe.py and calibration.py, run locally; ref 10.")
ex = [("01", "Transcript", "sample fixture", ["[30.5s] బెల్లం ఒక గిన్నె తీసుకోవాలి, ..."]),
      ("02", "Tool call", "fixture, not model", ['"vaguePhrase": "ఒక గిన్నె", "t": 34.0,', '"quantity": {"low":200,"high":250,"unit":"g"}']),
      ("03", "Validated", "validate(), real output", ["t 34.0 -> 30.5  (nearest transcript start)", 'source "estimated", needsCalibration true']),
      ("04", "Display", "display(), real output", ["about 200-250 g"]),
      ("05", "Calibrated", "apply_calibrations()", ["220 g (calibrated for Ammamma)"])]
for i, (n_, nm, tag, cl) in enumerate(ex):
    y = 1.8 + i * 0.84
    hline(s, L, 8.0, y - 0.05, CHAR if i == 0 else HAIR, 1.25 if i == 0 else 0.75)
    mono(s, L, y + 0.05, 0.5, n_, ORANGE if i == 4 else GREY)
    text(s, 1.2, y + 0.02, 1.9, 0.3, nm, size=14, bold=True)
    mono(s, 1.2, y + 0.34, 2.0, tag, GREY, size=9 if False else 10, h=0.4)
    code(s, 3.3, y + 0.04, 4.7, 0.6, cl, color=ORANGE if i == 4 else CHAR)
hline(s, L, 8.0, 6.0)
text(s, L, 6.1, 7.4, 0.5, "Rows 01–02: hand-written fixture. Rows 03–05: real code output.", size=14, bold=True)
vline(s, 8.35, 1.85, 6.5)
mono(s, 8.65, 1.85, 4, "Fig. B — Live app, same row")
h = pic(s, "s04_Picture30.png", 8.65, 2.2, 4.05)
text(s, 8.65, 2.2 + h + 0.15, 4.05, 0.9, "The seeded fixture shows 0:34. No transcript line starts there; snap() would show 0:30.", size=14)
mono(s, 8.65, 4.5, 4, "Fig. C — Frame at that second")
rect(s, 8.65, 4.85, 4.05, 1.65, fill=CHAR)
mono(s, 8.85, 5.0, 3.5, "Pending", ORANGE)
text(s, 8.85, 5.35, 3.7, 1.0, "Frame from the real clip", size=16, bold=True, color=IVORY)
N(s, 4)

# ================================================================ 05 architecture
s = content_slide(5, "04 — Architecture and AWS usage", "Seven AWS services, one SAM template",
                  "infra/template.yaml, contracts/openapi.yaml, backend/src/api.py; refs 3, 6.")
mono(s, L, 1.8, 8, "Fig. A — one template, CloudFormation stack andaaz")
hline(s, L, 8.55, 2.1, CHAR, 1.25)
nw, ng = 1.45, 0.2
r1 = [("Browser", "React; 1 frame per 5 s, max 30"), ("Amazon S3", "Video and frames, presigned PUT"),
      ("API Gateway", "HTTP API, 8 routes"), ("Lambda", "api.py, one handler per route"),
      ("DynamoDB", "Jobs, recipes, calibrations")]
for i, (nm, sub) in enumerate(r1):
    x = L + i * (nw + ng)
    node(s, x, 2.3, nw, 1.5, "", "out")
    text(s, x + 0.1, 2.38, nw - 0.2, 0.3, nm, size=14, bold=True)
    text(s, x + 0.1, 2.9, nw - 0.2, 0.85, sub, size=12, color=GREY)
    if i < 4:
        arrow(s, x + nw + 0.02, 3.05, x + nw + ng - 0.02, 3.05)
r2 = [("Step Functions", "andaaz-pipeline, 13 states"), ("Transcribe", "te, hi, ta, en-IN; word times"),
      ("Lambda x2", "build_recipe, save_recipe"), ("Bedrock", "Nova 2 Lite, forced tool call")]
for i, (nm, sub) in enumerate(r2):
    x = L + i * (nw + ng)
    if i == 0:
        rect(s, x, 4.3, nw, 1.5, fill=CHAR)
        text(s, x + 0.1, 4.38, nw - 0.2, 0.55, nm, size=14, bold=True, color=IVORY)
        text(s, x + 0.1, 4.95, nw - 0.2, 0.8, sub, size=12, color=ONDARK)
    else:
        rect(s, x, 4.3, nw, 1.5, outline=CHAR)
        text(s, x + 0.1, 4.38, nw - 0.2, 0.55, nm, size=14, bold=True)
        text(s, x + 0.1, 4.95, nw - 0.2, 0.8, sub, size=12, color=GREY)
    if i < 3:
        arrow(s, x + nw + 0.02, 5.05, x + nw + ng - 0.02, 5.05)
path(s, [(L + 3 * (nw + ng) + 0.7, 3.8), (L + 3 * (nw + ng) + 0.7, 4.05), (L + 0.7, 4.05), (L + 0.7, 4.3)], ORANGE, 1.25, False, True)
text(s, L, 6.0, 7.95, 0.7, "Every state also writes a progress event to DynamoDB. GET /recipes applies calibrations at read time.", size=14)
vline(s, 8.85, 1.85, 6.5)
mono(s, 9.15, 1.8, 3.5, "Fig. B — the 8 API routes")
hline(s, 9.15, R, 2.1, CHAR, 1.25)
for i, (v, p_) in enumerate([("POST", "/jobs"), ("POST", "/jobs/{jobId}/frames"), ("POST", "/jobs/{jobId}/start"), ("GET", "/jobs/{jobId}"),
                            ("GET", "/recipes/{recipeId}"), ("GET", "/families/{familyCode}/recipes"),
                            ("GET", "/cooks/{cookId}/calibrations"), ("PUT", "/cooks/{cookId}/calibrations")]):
    y = 2.25 + i * 0.55
    text(s, 9.15, y + 0.06, 0.47, 0.3, v, size=12, bold=True, font=MONO, color=ORANGE if v == "PUT" else CHAR)
    text(s, 9.62, y + 0.06, 3.11, 0.3, p_, size=11 if False else 12, font=MONO)
    hline(s, 9.15, R, y + 0.47)
N(s, 5)

# ================================================================ 06 pipeline
s = content_slide(6, "05 — Pipeline", "13 states, one wait loop, one way to fail",
                  "infra/statemachine.asl.json; Step Functions get-execution-history, 20 Dec 2026; refs 5, 10.")
cw5, g5 = 2.2, (CW - 5 * 2.2) / 4
rowA = ["MarkTranscribing", "StartTranscriptionJob", "WaitForTranscript · 5 s", "GetTranscriptionJob", "TranscriptReady?"]
rowB = ["MarkUnderstanding", "BuildRecipe", "MarkSaving", "SaveRecipe", "MarkDone"]
yA, yB, yC = 1.8, 2.75, 3.7
for i, t_ in enumerate(rowA):
    x = L + i * (cw5 + g5)
    node(s, x, yA, cw5, 0.5, t_)
    if i < 4:
        arrow(s, x + cw5 + 0.02, yA + 0.25, x + cw5 + g5 - 0.02, yA + 0.25)
for i, t_ in enumerate(rowB):
    x = L + i * (cw5 + g5)
    node(s, x, yB, cw5, 0.5, t_)
    if i < 4:
        arrow(s, x + cw5 + 0.02, yB + 0.25, x + cw5 + g5 - 0.02, yB + 0.25)
x3 = L + 2 * (cw5 + g5)
x5 = L + 4 * (cw5 + g5)
path(s, [(x5 + 0.5, yA + 0.5), (x5 + 0.5, yA + 0.62), (x3 + 1.1, yA + 0.62), (x3 + 1.1, yA + 0.52)], ORANGE, 1.25, True, True)
line(s, x5 + 1.7, yA + 0.5, x5 + 1.7, yA + 0.85, CHAR, 1.0)
line(s, x5 + 1.7, yA + 0.85, L + 1.1, yA + 0.85, CHAR, 1.0)
arrow(s, L + 1.1, yA + 0.85, L + 1.1, yB - 0.02)
for i, t_ in enumerate(["TranscriptionFailed", "MarkFailed", "Failed"]):
    x = L + i * (cw5 + g5)
    node(s, x, yC, cw5, 0.5, t_, "dark")
    if i < 2:
        arrow(s, x + cw5 + 0.02, yC + 0.25, x + cw5 + g5 - 0.02, yC + 0.25)
mono(s, L + 3 * (cw5 + g5), yC + 0.15, 4.5, "Catch on every task", ORANGE)
hline(s, L, R, 4.5)
mono(s, L, 4.65, 6, "Fig. B — real run j_dea7a10e1d, failed")
trows = [("MarkTranscribing", "0.090 s", False), ("StartTranscriptionJob", "0.172 s", False), ("MarkFailed", "0.091 s", False),
         ("Whole execution", "0.399 s", True), ("Upload to DONE, success", "Not run yet", True)]
for i, (a, b, bd) in enumerate(trows):
    y = 4.95 + i * 0.34
    text(s, L, y, 3.6, 0.3, a, size=14, bold=bd)
    text(s, 4.2, y, 1.6, 0.3, b, size=14, bold=bd, font=MONO if False else SANS, color=GREY if b.startswith("Not") else CHAR, align=PP_ALIGN.RIGHT)
    hline(s, L, 5.8, y + 0.31)
vline(s, 6.4, 4.65, 6.55)
mono(s, 6.7, 4.65, 6, "Fig. C — the same run in the app")
pic(s, "s06_Picture66.png", 6.7, 4.95, 4.45)
N(s, 6)

# ================================================================ 07 grounding
s = content_slide(7, "06 — Grounding", "The model proposes; code enforces",
                  "backend/src/build_recipe.py (SYSTEM_PROMPT, RECIPE_SCHEMA, validate), run locally; refs 2, 4.")
rect(s, L, 1.75, 5.9, 4.9, fill=CHAR)
mono(s, L + 0.25, 1.9, 5, "Fig. A — asked in SYSTEM_PROMPT, as written", ONDARK)
code(s, L + 0.25, 2.2, 5.5, 1.6,
     ["1. Never invent precision. If the cook gives a", "   vague measure (...), put their exact words in",
      "   vaguePhrase ... and estimate a RANGE (low < high)", "3. ... Only use times that appear in the transcript.",
      "4. originalQuote is the cook's words copied from", "   the transcript, in their language and script.", "   Never translate it."])
hline(s, L + 0.25, L + 5.65, 3.85, DRULE)
mono(s, L + 0.25, 3.95, 5, "Fig. B — tool schema, abridged", ONDARK)
code(s, L + 0.25, 4.25, 5.5, 1.2,
     ['"quantity": {', '  "unit": {"enum": ["g","ml","tsp","tbsp",', '           "cup","pinch","piece","count"]},',
      '  "source": {"enum": ["estimated","stated"]}}', 'toolChoice: {"any": {}}  # must call save_recipe'])
text(s, L + 0.25, 5.65, 5.4, 0.8, "Bedrock returns the tool's arguments; no free text is ever parsed.", size=14, color=ONDARK)
mono(s, 6.95, 1.85, 5.8, "Fig. C — enforced in validate(), real output")
hline(s, 6.95, R, 2.15, CHAR, 1.25)
for i, (a, b, c_) in enumerate([("Ingredient time", "34.0 → 30.5", "Snapped to the nearest transcript start"),
                                ("Step end", "500 → 142", "Clamped to the video length"),
                                ("Range", "250–200 → 200–250", "Low and high swapped"),
                                ("Unit “glass”", "rejected", "Returned once as a tool error")]):
    y = 2.25 + i * 0.7
    text(s, 6.95, y, 1.55, 0.6, a, size=14, bold=True)
    text(s, 8.5, y, 2.1, 0.6, b, size=14, bold=True, color=ORANGE if i == 3 else CHAR)
    text(s, 10.65, y, 2.08, 0.65, c_, size=12, color=GREY)
    hline(s, 6.95, R, y + 0.64)
mono(s, 6.95, 5.15, 5.8, "The tool error the model receives")
code(s, 6.95, 5.45, 5.78, 1.0, ["Fix these problems and call save_recipe again:", "ingredient 1 (Water): unit must be one of",
                              "['g', 'ml', 'tsp', 'tbsp', 'cup', 'pinch',", "'piece', 'count']"], color=CHAR)
N(s, 7)

# ================================================================ 08 dictionary
s = content_slide(8, "07 — Andaaz Dictionary", "Measure once, every recipe updates",
                  "backend/src/calibration.py and api.py, run locally; live app screenshot; ref 9.")
mono(s, L, 1.8, 7, "ఒక గిన్నె  /  oka ginne · phrase, Telugu", GREY, size=12, upper=False)
text(s, L, 2.1, 6.6, 0.5, "Her “one bowl” of jaggery", size=24, bold=True)
text(s, L, 2.65, 6.6, 0.3, "Measured once. Reused in every recipe she makes.", size=14, color=GREY)
hline(s, L, 7.2, 3.1)
mono(s, L, 3.2, 7, "Fig. A — apply_calibrations(), real output")
mono(s, L, 3.55, 6, "Before   estimated, needs calibration", GREY)
text(s, L, 3.8, 6, 0.4, "about 200-250 g", size=20, bold=True, color=GREY)
ax0, k = 0.8, 0.04          # 150 g at x=0.8, 0.04 in per gram
rect(s, ax0 + (200 - 150) * k, 4.45, 50 * k, 0.3, fill=CHAR)
rect(s, ax0 + (220 - 150) * k - 0.04, 4.35, 0.08, 0.5, fill=ORANGE)
hline(s, ax0, ax0 + 150 * k, 4.8, GREY, 0.75)
for g in (150, 200, 250, 300):
    mono(s, ax0 + (g - 150) * k - 0.2, 4.88, 0.5, str(g), GREY, h=0.2)
mono(s, ax0 + 150 * k + 0.3, 4.88, 0.3, "g", GREY, h=0.2)
mono(s, L, 5.2, 6, "After   calibrated", GREY)
text(s, L, 5.45, 6.6, 0.4, "220 g (calibrated for Ammamma)", size=20, bold=True)
mono(s, L, 5.95, 6.5, "Fig. B — the DynamoDB item, keyed per cook")
code(s, L, 6.2, 6.8, 0.45, ["pk COOK#c_4f16957231", "sk CAL#ఒక గిన్నె|jaggery   value \"220\"  unit \"g\""], color=CHAR, size=12)
vline(s, 7.6, 1.85, 6.5)
mono(s, 7.9, 1.8, 5, "Fig. C — live app, 220 g typed, not saved")
pic(s, "s08_Picture34.png", 7.9, 2.15, 4.4)
N(s, 8)

# ================================================================ 09 results
s = content_slide(9, "08 — Results", "What we can measure today, and what waits",
                  "docs/RESEARCH.md section 5; docs/deck/results.json; curl timings 20 Dec 2026; refs 7, 8.")
for x, t_ in [(L, "Metric"), (2.5, "How measured"), (6.6, "Result")]:
    mono(s, x, 1.8, 3, t_)
hline(s, L, 8.0, 2.1, CHAR, 1.25)
mets = [("Ingredients found", "Precision and recall vs a hand-written reference"), ("Steps covered", "Share of reference steps found"),
        ("Timestamps", "Share within 5 s of the true moment"), ("Range coverage", "Weighed amounts inside [low, high]"),
        ("Hallucinations", "Items with no support in audio or frames"), ("Transcribe WER", "Word error rate on a hand-typed excerpt")]
for i, (a, b) in enumerate(mets):
    y = 2.2 + i * 0.72
    text(s, L, y, 1.8, 0.6, a, size=14, bold=True)
    text(s, 2.5, y, 4.0, 0.65, b, size=14)
    text(s, 6.6, y, 1.4, 0.6, "Not run yet", size=14, bold=True, color=GREY)
    hline(s, L, 8.0, y + 0.66)
vline(s, 8.4, 1.85, 6.5)
mono(s, 8.7, 1.8, 4, "Fig. B — live API, median of 5")
hline(s, 8.7, R, 2.1, CHAR, 1.25)
for i, (v, r_) in enumerate([("129 ms", "GET /recipes/{recipeId}"), ("113 ms", "GET /families/{familyCode}/recipes"), ("115 ms", "GET /cooks/{cookId}/calibrations")]):
    y = 2.25 + i * 0.85
    text(s, 8.7, y, 4.0, 0.5, v, size=30, bold=True)
    text(s, 8.7, y + 0.5, 4.0, 0.3, r_, size=12, font=MONO, color=GREY)
mono(s, 8.7, 4.9, 4, "Per recipe")
text(s, 8.7, 5.2, 4.0, 0.7, "Upload to DONE: Not run yet\nAWS cost: not measured yet", size=14, bold=True)
text(s, 8.7, 6.0, 4.0, 0.55, "Warm GET calls from the team laptop, 2026-12-20 10:43 UTC.", size=12, color=GREY)
N(s, 9)

# ================================================================ 10 failure
s = content_slide(10, "09 — A real failure", "Our first real job failed in 0.4 seconds",
                  "Step Functions history and DynamoDB item JOB#j_dea7a10e1d; GET /jobs; api.py; infra/deploy-account.sh.")
mono(s, L, 1.8, 7, "2026-12-20 09:51:29 UTC · j_dea7a10e1d")
text(s, L, 2.1, 7.6, 0.9, "Transcribe refused the job at StartTranscriptionJob, after 0.172 s", size=22, bold=True)
code(s, L, 3.1, 7.6, 0.7, ["Transcribe.TranscribeException", "The AWS Access Key Id needs a subscription for the",
                           "service (Service: Transcribe, Status Code: 403)"], color=CHAR)
text(s, L, 3.95, 7.6, 0.6, "Cause: the new AWS account is not verified, so Transcribe and Bedrock refuse every call.", size=14)
hline(s, L, 8.2, 4.6)
mono(s, L, 4.7, 6, "Fig. A — what the family saw")
pic(s, "s10_Picture14.png", L, 5.0, 5.2)
text(s, L, 6.3, 7.6, 0.3, "Wrong cause shown: every Transcribe error maps to the audio message.", size=14, bold=True, color=ORANGE)
rect(s, 8.7, 1.75, 4.033, 4.9, fill=CHAR)
mono(s, 8.95, 1.95, 3.5, "What we did", ONDARK)
for i, t_ in enumerate(["Catch on every task: the job ends FAILED with its error stored, never stuck.",
                        "CloudFront made optional, so the stack deploys on an unverified account.",
                        "Plan B: deploy-account.sh checks Transcribe and Bedrock, then deploys elsewhere.",
                        "A seeded recipe, so the demo never waits on a live run."]):
    y = 2.35 + i * 1.07
    mono(s, 8.95, y, 0.5, f"{i + 1:02d}", ONDARK)
    text(s, 9.5, y - 0.03, 3.0, 1.0, t_, size=14, color=IVORY)
    if i < 3:
        hline(s, 8.95, 12.5, y + 0.95, DRULE)
N(s, 10)

# ================================================================ 11 demo flow
s = content_slide(11, "10 — Demo flow", "The 2:50 video, beat by beat",
                  "demo/script.md, demo/aws-console-tabs.md; screenshots of the live app at 390 px.")
bw, bg = 1.4, (CW - 8 * 1.4) / 7
hline(s, L, R, 1.88, CHAR, 1.5)
beats = [("0:00", "Her “thoda sa”"), ("0:15", "Title card"), ("0:25", "Pick the video"), ("0:55", "Behind the scenes"),
         ("1:15", "The recipe"), ("1:50", "Measure it"), ("2:20", "Her dictionary"), ("2:30", "AWS console")]
imgs = {2: "s11_Picture22.png", 3: "s11_Picture27.png", 4: "s11_Picture32.png", 5: "s11_Picture37.png", 6: "s11_Picture42.png"}
for i, (t_, nm) in enumerate(beats):
    x = L + i * (bw + bg)
    rect(s, x, 1.81, 0.14, 0.14, fill=ORANGE if i == 0 else CHAR)
    mono(s, x, 2.05, 1.4, t_, CHAR, size=12)
    text(s, x, 2.4, bw, 0.55, nm, size=14, bold=True)
    if i in imgs:
        pic(s, imgs[i], x, 3.0, bw)
    else:
        rect(s, x, 3.0, bw, 3.03, fill=CHAR)
        lab = {0: "Real clip: pending", 1: "Grandma doesn't measure.", 7: "5 tabs, Step Functions first"}[i]
        mono(s, x + 0.12, 3.15, bw - 0.24, lab, ORANGE if i == 0 else ONDARK, h=0.9)
text(s, L, 6.2, 12.1, 0.55, "Rule from the script: never depend on a live run. The 0:55 screen is shown here on a real failed job.", size=14)
N(s, 11)

# ================================================================ 12 AI + next
s = content_slide(12, "11 — AI tools and next steps", "Which AI did what, and what comes next",
                  "README.md (AI tools used); docs/RESEARCH.md section 6 (limitations).")
mono(s, L, 1.85, 5, "AI tools used")
hline(s, L, 7.0, 2.15, CHAR, 1.25)
for i, (a, b) in enumerate([("Claude Code", "Build time: code, infra, docs and this deck, directed and reviewed by the team."),
                            ("Bedrock, Nova 2 Lite", "Run time: reads transcript and frames, fills the save_recipe tool."),
                            ("Amazon Transcribe", "Run time: speech to words with timestamps.")]):
    y = 2.3 + i * 1.0
    text(s, L, y, 6.4, 0.35, a, size=17, bold=True)
    text(s, L, y + 0.4, 6.4, 0.5, b, size=14, color=GREY)
    hline(s, L, 7.0, y + 0.92)
vline(s, 7.4, 1.85, 5.2)
mono(s, 7.8, 1.85, 5, "Next")
hline(s, 7.8, R, 2.15, CHAR, 1.25)
for i, t_ in enumerate(["Run the evaluation on the real clip and 3–5 family videos.", "Check each quote against the transcript.",
                        "Private family books with Amazon Cognito."]):
    y = 2.3 + i * 1.0
    text(s, 7.8, y, 0.9, 0.6, f"{i + 1:02d}", size=30, bold=True)
    text(s, 8.8, y + 0.05, 3.9, 0.85, t_, size=14)
    hline(s, 7.8, R, y + 0.92)
rect(s, L, 5.55, CW, 1.1, fill=CHAR)
text(s, L + 0.4, 5.55, 11.3, 1.1, [[("Every family has a recipe nobody wrote down. Andaaz ", {}), ("writes it.", {"color": ORANGE})]],
     size=26, bold=True, color=IVORY, anchor=MSO_ANCHOR.MIDDLE)
N(s, 12)

# ================================================================ 13 references (hidden)
s = new_slide()
header(s, "Appendix — References")
title(s, "References")
footer(s, "web-verified; full list of 21 sources in docs/RESEARCH.md, section 7.", "Appendix")
refs = [
    "Zhou, Xu, Corso. Towards Automatic Learning of Procedures from Web Instructional Videos (YouCook2). AAAI 2018. arxiv.org/abs/1703.09788",
    "Miech et al. HowTo100M: Learning a Text-Video Embedding by Watching Hundred Million Narrated Video Clips. ICCV 2019. arxiv.org/abs/1906.03327",
    "AWS. Amazon Transcribe Developer Guide: Supported languages. docs.aws.amazon.com / transcribe / supported-languages",
    "AWS. Amazon Bedrock API Reference: ToolChoice (Converse). docs.aws.amazon.com / bedrock / API_runtime_ToolChoice",
    "AWS. Step Functions Developer Guide: AWS SDK service integrations. docs.aws.amazon.com / step-functions / supported-services-awssdk",
    "AWS. Amazon Bedrock User Guide: Nova 2 Lite model card. docs.aws.amazon.com / bedrock / model-card-amazon-nova-2-lite",
    "Bhogale et al. Vistaar: Diverse Benchmarks and Training Sets for Indian Language ASR. Interspeech 2023. arxiv.org/abs/2305.15386",
    "Ji et al. Survey of Hallucination in Natural Language Generation. ACM Computing Surveys 55(12), 2023. doi.org/10.1145/3571730",
    "Li, Menon, Ghosh, Srivastava. Pragmatic Reasoning Unlocks Quantifier Semantics for Foundation Models. EMNLP 2023. aclanthology.org/2023.emnlp-main.38",
    "AWS. Amazon Transcribe Developer Guide: Data input and output. docs.aws.amazon.com / transcribe / how-input",
]
vline(s, 6.667, 1.85, 6.55)
for i, ref in enumerate(refs):
    c, k_ = divmod(i, 5)
    x, y = [L, 6.933][c], 1.85 + k_ * 0.92
    mono(s, x, y + 0.02, 0.45, f"{i + 1:02d}", ORANGE)
    text(s, x + 0.5, y, 5.3, 0.82, ref, size=12)
    if k_ < 4:
        hline(s, x, x + 5.8, y + 0.86)
s._element.set("show", "0")
N(s, 13)

for sl in prs.slides:
    fade(sl)
prs.save(OUT)
print("wrote", OUT)

# ---------------------------------------------------------------- audit
FONTS = {(SANS, False): "LiberationSans-Regular.ttf", (SANS, True): "LiberationSans-Bold.ttf",
         (MONO, False): "LiberationMono-Regular.ttf", (MONO, True): "LiberationMono-Bold.ttf"}
_cache = {}


def _font(name, bold, size_pt):
    key = (name, bold, size_pt)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join("/usr/share/fonts/truetype/liberation", FONTS[(name, bold)]), size_pt * 10)
    return _cache[key]


def _width_in(runs_text, font, bold, size, spc):
    # measured at 10 px per pt => px / 720 = inches
    return (_font(font, bold, size).getlength(runs_text) + len(runs_text) * spc / 100 * 10) / 720


def para_height(p, box_w):
    """Greedy word wrap of one paragraph; returns (height_in, longest_word_overflow)."""
    runs = [r for r in p.runs if r.text]
    if not runs:
        return 0.2, False
    f0 = runs[0].font
    size = max(r.font.size.pt for r in runs)
    name, bold = f0.name, bool(f0.bold)
    spc = int(runs[0]._r.get_or_add_rPr().get("spc", "0"))
    txt = "".join(r.text for r in runs)
    words, lines, cur, overflow = txt.split(" "), 1, "", False
    for wd in words:
        trial = (cur + " " + wd) if cur else wd
        if _width_in(trial, name, bold, size, spc) <= box_w + 0.01:
            cur = trial
        else:
            if _width_in(wd, name, bold, size, spc) > box_w + 0.01:
                overflow = True
            lines += 1 if cur else 0
            cur = wd
    ls = p.line_spacing if isinstance(p.line_spacing, float) else 1.0
    return lines * size * 1.17 * ls / 72, overflow


def audit(path_):
    deck = Presentation(path_)
    problems = []
    visible = [sl for sl in deck.slides if sl._element.get("show") != "0"]
    hidden = [sl for sl in deck.slides if sl._element.get("show") == "0"]
    if (len(visible), len(hidden)) != (12, 1):
        problems.append(f"slide count visible={len(visible)} hidden={len(hidden)}")
    for idx, sl in enumerate(deck.slides, 1):
        xml = etree.tostring(sl._element).decode()
        for v in set(__import__("re").findall(r'srgbClr val="([0-9A-Fa-f]{6})"', xml)):
            if v.upper() not in PALETTE:
                problems.append(f"slide {idx}: colour {v} not in palette")
        if "schemeClr" in xml:
            problems.append(f"slide {idx}: theme colour reference left in a shape")
        for sz in __import__("re").findall(r'\bsz="(\d+)"', xml):
            if int(sz) < 1000 or (int(sz) < 1200 and MONO not in xml):
                problems.append(f"slide {idx}: font size {int(sz) / 100}pt below 10pt")
        if "<p:transition" not in xml:
            problems.append(f"slide {idx}: no fade transition")
        orange = sum(ORANGE in etree.tostring(sh._element).decode() for sh in sl.shapes)
        if sl._element.get("show") != "0" and orange > 3:
            problems.append(f"slide {idx}: {orange} orange elements (max 3)")
        for sh in sl.shapes:
            x, y, w, h = (Emu(v).inches for v in (sh.left, sh.top, sh.width, sh.height))
            if x < -0.001 or y < -0.001 or x + w > SW + 0.001 or y + h > SH + 0.001:
                problems.append(f"slide {idx}: shape '{sh.name}' outside slide ({x:.2f},{y:.2f},{w:.2f},{h:.2f})")
            if not sh.has_text_frame or not sh.text_frame.text.strip():
                continue
            total, over = 0.0, False
            for p in sh.text_frame.paragraphs:
                ph, o = para_height(p, w)
                total += ph + (p.space_after.pt / 72 if p.space_after else 0)
                over |= o
            snippet = sh.text_frame.text[:40].replace("\n", " ")
            if over:
                problems.append(f"slide {idx}: a word is wider than its box: '{snippet}'")
            if total > h + 0.04:
                problems.append(f"slide {idx}: text needs {total:.2f}in, box is {h:.2f}in: '{snippet}'")
    return problems


issues = audit(OUT)
for p in issues:
    print("AUDIT:", p)
print("audit:", "PASS" if not issues else f"{len(issues)} issue(s)")
sys.exit(1 if issues else 0)
