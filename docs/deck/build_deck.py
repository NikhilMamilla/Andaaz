"""Build docs/deck/Andaaz-deck.pptx: 12 visible slides + 1 hidden references slide.

Style: docs/PPT-STYLE.md (Swiss editorial). Run:  .venv/Scripts/python.exe docs/deck/build_deck.py
Real results come from docs/deck/results.json: null renders as "Not run yet" or a labelled placeholder,
so numbers from the real clip can be dropped in later without touching the layout.
The script ends with an audit (font floor, text fit, bounds, palette, orange count, image frames,
fade, slide counts) and exits non-zero if anything fails.
"""
import json
import os
import re
import sys

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "Andaaz-deck.pptx")
ASSETS = os.path.join(HERE, "assets")
RES = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
ASL = json.load(open(os.path.join(ROOT, "infra", "statemachine.asl.json"), encoding="utf-8"))

IVORY, CHAR, GREY, HAIR = "F3EFE6", "151515", "7A756B", "C9C3B6"
ORANGE, ONDARK, DRULE = "E8572A", "A9A398", "3A3935"
PALETTE = {IVORY, CHAR, GREY, HAIR, ORANGE, ONDARK, DRULE}
SANS, MONO = "Arial", "Courier New"
SW, SH = 13.333, 7.5
L, R = 0.6, 12.733          # outer margins
CW = R - L                  # content width
TOTAL = 12                  # visible slides
NOT_RUN = "Not run yet"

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


def text(s, x, y, w, h, paras, size=14, color=CHAR, bold=False, font=SANS,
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


def _upper(t):
    # mono labels are uppercase, except `code identifiers` in backticks
    return "".join(part if i % 2 else part.upper() for i, part in enumerate(t.split("`")))


def mono(s, x, y, w, t, color=GREY, size=12, align=PP_ALIGN.LEFT, upper=True, h=None):
    return text(s, x, y, w, h or size * 1.25 / 72 + 0.03, _upper(t) if upper else t.replace("`", ""),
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


def rect(s, x, y, w, h, fill=None, outline=None, width=0.75, dash=False):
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
        if dash:
            r.line.dash_style = MSO_LINE.DASH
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


def picture(s, file, x, y, w, h, crop=None, align="left"):
    """Fit an image (optionally cropped: fractions top/bottom/left/right) inside w x h, keep its
    aspect, and frame it with a hairline. Returns the placed (w, h)."""
    file = file if os.path.isabs(file) else os.path.join(ROOT, file)
    iw, ih = Image.open(file).size
    c = {"top": 0, "bottom": 0, "left": 0, "right": 0, **(crop or {})}
    iw, ih = iw * (1 - c["left"] - c["right"]), ih * (1 - c["top"] - c["bottom"])
    k = min(w / iw, h / ih)
    pw, ph = iw * k, ih * k
    px = x + (w - pw) / 2 if align == "center" else x
    pic = s.shapes.add_picture(file, Inches(px), Inches(y), Inches(pw), Inches(ph))
    pic.crop_top, pic.crop_bottom, pic.crop_left, pic.crop_right = c["top"], c["bottom"], c["left"], c["right"]
    rect(s, px, y, pw, ph, outline=HAIR, width=0.75)
    return pw, ph


def placeholder(s, x, y, w, h, label):
    rect(s, x, y, w, h, outline=GREY, width=0.75, dash=True)
    mono(s, x + 0.2, y + h / 2 - 0.3, w - 0.4, label, GREY, h=0.6)


def code(s, x, y, w, h, lines, size=12, color=IVORY):
    rect(s, x, y, w, h, fill=CHAR)
    return text(s, x + 0.18, y + 0.14, w - 0.36, h - 0.24, lines, size=size, color=color, font=MONO)


def header(s, label):
    mono(s, L, 0.28, 7.5, label, CHAR)
    mono(s, R - 5, 0.28, 5, "Andaaz / Team Andaaz", GREY, align=PP_ALIGN.RIGHT)
    hline(s, L, R, 0.62, CHAR, 0.75)


def title(s, t):
    text(s, L, 0.8, CW, 0.8, t, size=34, bold=True)


def footer(s, sources, page):
    hline(s, L, R, 6.82, HAIR, 0.75)
    text(s, L, 6.9, 10.3, 0.25, "Sources: " + sources, size=12, color=GREY)
    mono(s, R - 1.8, 6.9, 1.8, page, GREY, align=PP_ALIGN.RIGHT)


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


def res(v, kind="pct"):
    """Render a results.json value; null means the run has not happened."""
    if v is None:
        return NOT_RUN
    return {"pct": lambda: f"{v * 100:.0f} %", "sec": lambda: f"{v:.1f} s", "usd": lambda: f"${v:.3f}",
            "num": lambda: f"{v:g}"}[kind]()


CLIP_FRAME = RES["clip"]["frame_image"]
MEAS = RES["measured"]
FAILED = MEAS["failed_execution"]

# ---------------------------------------------------------------- 01 cover
s = new_slide(CHAR)
mono(s, L, 0.28, 8, "Team Andaaz / AWS x WeMakeDevs Winter Hacks", ONDARK)
mono(s, R - 3, 0.28, 3, "December 2026", ONDARK, align=PP_ALIGN.RIGHT)
hline(s, L, R, 0.62, DRULE)
text(s, L, 1.05, 7.8, 2.2, [[("Andaaz", {}), (".", {"color": ORANGE})]], size=130, bold=True, color=IVORY)
mono(s, L, 3.55, 6, "an · daaz  /  noun", ONDARK, size=14, upper=False)
text(s, L, 3.95, 7.4, 0.5, "Estimate; the measure of a cook's hand.", size=26, bold=True, color=IVORY)
text(s, L, 4.55, 7.4, 0.3, "Hindi and Urdu, said of anything done by feel.", size=14, color=ONDARK)
vline(s, 8.6, 1.3, 5.4, DRULE)
mono(s, 9.0, 1.35, 3.7, "What it does", ONDARK)
text(s, 9.0, 1.75, 3.733, 2.4,
     "Turns a phone video of an elder cooking into a written recipe. Every step is tied to its second. "
     "Every vague measure stays honest.",
     size=17, color=IVORY)
text(s, 9.0, 4.45, 3.733, 0.6, "Grandma doesn't measure.\nAndaaz does.", size=16, bold=True, color=ONDARK)
hline(s, L, R, 5.85, DRULE)
credits = [("Nikhil Mamilla", "Contracts, infra, backend"),
           ("Mukundh Dubasi", "Frontend, demo"),
           ("Built on AWS", "One SAM stack, ap-south-1"),
           ("Four languages", "te-IN, hi-IN, ta-IN, en-IN"),
           ("Winter Hacks 2026", "AWS x WeMakeDevs")]
for i, (name, role) in enumerate(credits):
    x = L + i * 2.45
    text(s, x, 6.0, 2.3, 0.25, name, size=14, bold=True, color=IVORY)
    text(s, x, 6.32, 2.3, 0.45, role, size=12, color=ONDARK)
notes(s, "Andaaz is Hindi and Urdu for an estimate, the measure of a cook's hand. "
         "Our grandmothers cook by feel, and their recipes disappear with them. "
         "Andaaz turns a phone video of an elder cooking into a recipe that is honest about what was said and when. "
         "Nikhil built the contracts, infrastructure and backend; Mukundh built the frontend and leads the demo.")

# ---------------------------------------------------------------- 02 problem
s = content_slide(2, "01 — Problem", "Ammamma's recipe has no grams in it",
                  "contracts/sample-recipe.json (Telugu line), contracts/SPEC.md (Hindi phrase). Both are examples, not survey data.")
clips = [("Clipping 01 — Telugu, sample recipe", "“బెల్లం ఒక గిన్నె”", "Jaggery, one bowl. Which bowl?"),
         ("Clipping 02 — Hindi", "“Thoda sa namak.”", "A little salt. How little?")]
for i, (lab, quote, gloss) in enumerate(clips):
    y = 1.95 + i * 1.75
    mono(s, L, y, 6.4, lab)
    text(s, L, y + 0.32, 6.4, 0.7, quote, size=34, bold=True)
    text(s, L, y + 1.08, 6.4, 0.3, gloss, size=16, color=GREY)
    hline(s, L, 6.9, y + 1.55)
text(s, L, 5.6, 6.3, 0.65,
     [[("Written down, they become invented grams or vanish. Andaaz keeps her words and an ", {}),
       ("honest range.", {"color": ORANGE})]], size=16, bold=True)
mono(s, 7.4, 1.95, R - 7.4, "Fig. A — Her hand, the second she says it")
if CLIP_FRAME:
    picture(s, CLIP_FRAME, 7.4, 2.3, R - 7.4, 3.0)
else:
    placeholder(s, 7.4, 2.3, R - 7.4, 3.0, "Frame from the real clip:\npending (AWS account verification)")
text(s, 7.4, 5.5, R - 7.4, 0.55, "The real clip has not been filmed and run yet; this frame fills in from results.json.",
     size=14, color=GREY)
notes(s, "Home recipes are spoken, not written, and full of vague measures: one bowl of jaggery, a little salt. "
         "Written down by hand they either gain fake precision or lose the cook's voice; Andaaz keeps her words and states a range. "
         "The frame on the right is a placeholder until our real cooking clip runs through the pipeline. "
         "CHECK BEFORE PRESENTING: the Telugu phrase on this slide (and any Tamil phrase added later) still needs a native-speaker check.")

# ---------------------------------------------------------------- 03 why andaaz
s = content_slide(3, "02 — Why Andaaz", "Five judging criteria, five things we built",
                  "infra/template.yaml, backend/src, frontend/src/pages, demo/script.md; prior work refs 1–2.")
cols3 = [(L, 2.2, "Criterion"), (2.95, 4.6, "What we built"), (7.85, R - 7.85, "Evidence")]
for x, w, lab in cols3:
    mono(s, x, 1.9, w, lab)
hline(s, L, R, 2.17, CHAR, 1.25)
why = [("Idea and impact", "Her recipe, in her words, with honest ranges",
        "Vague phrase → range → one calibration per cook. Prior work is English and skips amounts [1, 2]."),
       ("Built on AWS", "One SAM stack, 7 AWS services in the data path",
        "S3, API Gateway, Lambda, Step Functions, Transcribe, Bedrock, DynamoDB."),
       ("Design and usability", "Tap an ingredient, the video jumps to that second",
        "5 screens on phone and laptop; “Measure it” is one tap (slide 08)."),
       ("Execution", "8 live API routes; failures end cleanly",
        "13-state machine with a Catch on every task (slides 06, 10)."),
       ("Demo", "A 2:50 story that never waits on a live run",
        "demo/script.md, with a seeded recipe as fallback (slide 11).")]
for i, (crit, built, ev) in enumerate(why):
    y = 2.27 + i * 0.86
    mono(s, L, y + 0.1, 2.2, crit, CHAR, h=0.45)
    text(s, 2.95, y + 0.07, 4.6, 0.6, built, size=16, bold=True)
    text(s, 7.85, y + 0.08, R - 7.85, 0.6, ev, size=14, color=GREY)
    if i < len(why) - 1:
        hline(s, L, R, y + 0.8)
notes(s, "This maps the five judging criteria to what is actually built and where to find it. "
         "The idea is honest ranges plus a per-cook calibration; the AWS side is one SAM stack with seven services in the data path. "
         "Execution and demo are backed by real artefacts: eight live routes, a 13-state machine that always ends cleanly, and a demo script that never depends on a live run.")

# ---------------------------------------------------------------- 04 worked example
s = content_slide(4, "03 — Worked example", "One ingredient, from her words to grams",
                  "contracts/sample-recipe.json; backend/src/build_recipe.py and calibration.py, run locally; ref 10.")
chain = [("01 Transcript", "sample fixture", ["[30.5s] బెల్లం ఒక గిన్నె తీసుకోవాలి, ..."], 0.5),
         ("02 Tool call", "fixture, not model",
          ['"vaguePhrase": "ఒక గిన్నె", "t": 34.0,', '"quantity": {"low":200,"high":250,"unit":"g"}'], 0.88),
         ("03 Validated", "validate(), real output",
          ["t 34.0 -> 30.5  (nearest transcript start)", 'source "estimated", needsCalibration true'], 0.78),
         ("04 Display", "display(), real output", ["about 200-250 g"], 0.5),
         ("05 Calibrated", "apply_calibrations()", [[("220 g (calibrated for Ammamma)", {"color": ORANGE})]], 0.5)]
y = 1.95
for lab, sub, lines, h in chain:
    mono(s, L, y + 0.03, 2.0, lab, CHAR, upper=False)
    text(s, L, y + 0.27, 2.0, 0.25, sub, size=12, color=GREY)
    code(s, 2.7, y, 5.4, h, lines, size=13)
    y += h + 0.24
text(s, L, y + 0.02, 7.5, 0.45,
     "Rows 01–02: hand-written fixture. Rows 03–05: real code output.", size=14, color=GREY)
mono(s, 8.55, 1.95, R - 8.55, "Fig. B — Live app, same row")
pw, ph = picture(s, os.path.join(ASSETS, "recipe-jaggery-1440.png"), 8.55, 2.3, R - 8.55, 1.2)
text(s, 8.55, 2.3 + ph + 0.15, R - 8.55, 0.8,
     "The seeded fixture shows ▶ 0:34. No transcript line starts there; snap() would show 0:30.",
     size=14, color=GREY)
mono(s, 8.55, 4.3, R - 8.55, "Fig. C — Frame at that second")
if CLIP_FRAME:
    picture(s, CLIP_FRAME, 8.55, 4.62, R - 8.55, 1.95)
else:
    placeholder(s, 8.55, 4.62, R - 8.55, 1.95, "Frame from the real clip:\npending")
notes(s, "Follow one ingredient, jaggery, end to end. The transcript line and the tool call are our hand-written contract fixture, not model output, because Bedrock is not open on our account yet. "
         "Everything after that is the real code: validate snaps the cited 34 seconds to the real transcript start at 30.5, marks it estimated, and builds the display text; the calibration turns the range into 220 grams. "
         "On the right is the same row in the live app; the fixture skipped validation, which is why it still shows 0:34.")

# ---------------------------------------------------------------- 05 architecture
s = content_slide(5, "04 — Architecture and AWS usage", "Seven AWS services, one SAM template",
                  "infra/template.yaml, contracts/openapi.yaml, backend/src/api.py; refs 3, 6.")
NW, NH = 1.65, 1.05
cx = [L, 2.6, 4.6, 6.6]
ry = [1.95, 3.45, 4.95]


def node(c, r, name, desc, fill=None, outline=CHAR, width=0.75):
    x, y = cx[c], ry[r]
    rect(s, x, y, NW, NH, fill=fill, outline=None if fill else outline, width=width)
    on = fill == CHAR
    text(s, x + 0.12, y + 0.1, NW - 0.24, 0.28, name, size=14, bold=True, color=IVORY if on else CHAR)
    text(s, x + 0.12, y + 0.42, NW - 0.24, 0.6, desc, size=12, color=ONDARK if on else GREY)


node(0, 1, "Browser", "React; 1 frame per 5 s, max 30")
node(1, 0, "Amazon S3", "Video and frames, presigned PUT")
node(1, 1, "API Gateway", "HTTP API, 8 routes")
node(2, 1, "Lambda", "api.py, one handler per route")
node(2, 0, "DynamoDB", "Jobs, recipes, calibrations")
node(3, 1, "Step Functions", "andaaz-pipeline, 13 states", fill=CHAR)
node(3, 0, "Transcribe", "te, hi, ta, en-IN; word times")
node(3, 2, "Lambda x2", "build_recipe, save_recipe")
node(2, 2, "Bedrock", "Nova 2 Lite, forced tool call", outline=ORANGE, width=1.5)
node(1, 2, "AWS SAM", "One template, CloudFormation stack andaaz")
mid = lambda r: ry[r] + NH / 2
path(s, [(L + NW / 2, ry[1]), (L + NW / 2, mid(0)), (cx[1], mid(0))], color=CHAR, width=1.0, dash=False)
line(s, L + NW, mid(1), cx[1], mid(1), CHAR, 1.0, arrow=True)
line(s, cx[1] + NW, mid(1), cx[2], mid(1), CHAR, 1.0, arrow=True)
line(s, cx[2] + NW / 2, ry[1], cx[2] + NW / 2, ry[0] + NH, CHAR, 1.0, arrow=True)
line(s, cx[2] + NW, mid(1), cx[3], mid(1), CHAR, 1.0, arrow=True)
line(s, cx[3] + NW / 2, ry[1], cx[3] + NW / 2, ry[0] + NH, CHAR, 1.0, arrow=True)
line(s, cx[3] + NW / 2, ry[1] + NH, cx[3] + NW / 2, ry[2], CHAR, 1.0, arrow=True)
line(s, cx[3], mid(2), cx[2] + NW, mid(2), ORANGE, 1.5, arrow=True)
text(s, L, 6.15, 7.7, 0.55,
     "Every state also writes a progress event to DynamoDB. GET /recipes applies calibrations at read time.",
     size=14, color=GREY)
rx5 = 8.75
mono(s, rx5, 1.95, R - rx5, "Fig. B — The 8 API routes")
hline(s, rx5, R, 2.22, CHAR, 1.25)
routes = [("POST", "/jobs"), ("POST", "/jobs/{jobId}/frames"), ("POST", "/jobs/{jobId}/start"), ("GET", "/jobs/{jobId}"),
          ("GET", "/recipes/{recipeId}"), ("GET", "/families/{familyCode}/recipes"),
          ("GET", "/cooks/{cookId}/calibrations"), ("PUT", "/cooks/{cookId}/calibrations")]
for i, (m, p) in enumerate(routes):
    y = 2.3 + i * 0.5
    text(s, rx5, y + 0.1, 0.6, 0.25, m, size=13, bold=True, font=MONO, color=ORANGE if m == "PUT" else CHAR)
    text(s, rx5 + 0.62, y + 0.1, R - rx5 - 0.62, 0.25, p, size=13, font=MONO)
    if i < len(routes) - 1:
        hline(s, rx5, R, y + 0.46)
notes(s, "The browser samples frames itself and uploads the video straight to S3 with a presigned URL. "
         "API Gateway and one Lambda serve all eight routes; starting a job launches the Step Functions state machine, which calls Transcribe, then a Lambda that calls Bedrock with Nova 2 Lite. "
         "Everything is deployed by one SAM template as the CloudFormation stack andaaz, and the PUT route on the right is the Andaaz Dictionary.")

# ---------------------------------------------------------------- 06 pipeline
s = content_slide(6, "05 — Pipeline", "13 states, one wait loop, one way to fail",
                  "infra/statemachine.asl.json; Step Functions get-execution-history, 20 Dec 2026; refs 5, 10.")
states = ASL["States"]
main, cur, loop_to, fail_from = [], ASL["StartAt"], None, None
while cur:
    main.append(cur)
    st = states[cur]
    if st["Type"] == "Choice":
        loop_to = st["Default"]
        nxt = {c["StringEquals"]: c["Next"] for c in st["Choices"]}
        fail_from, cur = nxt["FAILED"], nxt["COMPLETED"]
    else:
        cur = None if st.get("End") else st.get("Next")
fail_col, cur = [], fail_from
while cur:
    fail_col.append(cur)
    cur = states[cur].get("Next")
assert len(main) + len(fail_col) == len(states) == 13, (main, fail_col)
FAILED_AT = "StartTranscriptionJob"   # where the real run stopped (results.json measured.failed_execution)
gx, gw, nh, pitch, gy = 0.85, 2.75, 0.34, 0.455, 1.9
fx, fw = 4.05, 2.2
pos = {}
if RES["stepfunctions_success_graph"]:
    picture(s, RES["stepfunctions_success_graph"], L, 1.9, 6.0, 4.6)
else:
    for i, name in enumerate(main):
        pos[name] = (gx, gy + i * pitch, gw)
    row = {n: i for i, n in enumerate(main)}
    for k, name in enumerate(fail_col):
        pos[name] = (fx, gy + (row["TranscriptReady?"] + k) * pitch, fw)
    pos[fail_col[1]] = (fx, gy + (row["TranscriptReady?"] + 2) * pitch, fw)
    pos[fail_col[2]] = (fx, gy + (row["TranscriptReady?"] + 3) * pitch, fw)
    for name, (x, y, w) in pos.items():
        st = states[name]
        label = name + (f" · {st['Seconds']} s" if st["Type"] == "Wait" else "")
        stop = st["Type"] == "Fail"
        rect(s, x, y, w, nh, fill=CHAR if stop else None,
             outline=None if stop else (ORANGE if name == FAILED_AT else CHAR), width=1.5 if name == FAILED_AT else 0.75)
        text(s, x + 0.1, y + 0.07, w - 0.2, 0.22, label, size=12, font=MONO, color=IVORY if stop else CHAR)
    for a, b in zip(main, main[1:]):
        x, y, w = pos[a]
        line(s, x + 0.3, y + nh, x + 0.3, pos[b][1], CHAR, 1.0, arrow=True)
    ready_y = pos["TranscriptReady?"][1] + nh / 2
    line(s, gx + gw, ready_y, fx, ready_y, CHAR, 1.0, arrow=True)
    for a, b in zip(fail_col, fail_col[1:]):
        x, y, w = pos[a]
        line(s, x + 0.3, y + nh, x + 0.3, pos[b][1], CHAR, 1.0, arrow=True)
    wy = pos[loop_to][1] + nh / 2
    path(s, [(gx, ready_y), (gx - 0.2, ready_y), (gx - 0.2, wy), (gx, wy)])
    sy = pos[FAILED_AT][1] + nh / 2
    my = pos["MarkFailed"][1] + nh / 2
    path(s, [(gx + gw, sy), (6.5, sy), (6.5, my), (fx + fw, my)], dash=False)
    mono(s, fx, sy - 0.32, 2.4, "Catch on every task", GREY)
rx6 = 7.0
mono(s, rx6, 1.9, R - rx6, f"Fig. B — Real run `{FAILED['job_id']}`, failed")
hline(s, rx6, R, 2.17, CHAR, 1.25)
trows = [(n, f"{v:.3f} s") for n, v in FAILED["states_sec"].items()]
trows += [("Whole execution", f"{FAILED['total_sec']:.3f} s"),
          ("Upload to DONE, success", res(RES["timings_sec"]["upload_to_done"], "sec"))]
for i, (k, v) in enumerate(trows):
    y = 2.25 + i * 0.4
    bold = k == "Whole execution"
    text(s, rx6, y + 0.07, 3.6, 0.25, k, size=14, bold=bold)
    text(s, R - 2.0, y + 0.07, 2.0, 0.25, v, size=14, bold=bold, font=MONO, align=PP_ALIGN.RIGHT)
    if i < len(trows) - 1:
        hline(s, rx6, R, y + 0.38)
mono(s, rx6, 4.4, R - rx6, "Fig. C — The same run in the app")
picture(s, os.path.join(ASSETS, "job-failed-timeline-1440.png"), rx6, 4.72, R - rx6, 1.95)
notes(s, "This graph is drawn straight from our state machine definition: thirteen states, a five-second wait loop while Transcribe works, and a Catch on every task that routes to MarkFailed. "
         "On the right are real timings from our latest execution: it failed at StartTranscriptionJob after 0.172 seconds, because Transcribe is not enabled on our new account yet. "
         "A successful run's timings will fill in from results.json; until then they read Not run yet.")

# ---------------------------------------------------------------- 07 trust vs enforce
s = content_slide(7, "06 — Grounding", "The model proposes; code enforces",
                  "backend/src/build_recipe.py (SYSTEM_PROMPT, RECIPE_SCHEMA, validate), run locally; refs 2, 4.")
mono(s, L, 1.9, 5.8, "Fig. A — Asked in `SYSTEM_PROMPT`, as written")
code(s, L, 2.2, 5.8, 1.65, ["1. Never invent precision. If the cook gives a",
                            "   vague measure (...), put their exact words in",
                            "   vaguePhrase ... and estimate a RANGE (low < high)",
                            "3. ... Only use times that appear in the transcript.",
                            "4. originalQuote is the cook's words copied from",
                            "   the transcript, in their language and script.",
                            "   Never translate it."], size=12)
mono(s, L, 4.0, 5.8, "Fig. B — Tool schema, abridged")
code(s, L, 4.3, 5.8, 1.45, ['"quantity": {',
                            '  "unit": {"enum": ["g","ml","tsp","tbsp",',
                            '           "cup","pinch","piece","count"]},',
                            '  "source": {"enum": ["estimated","stated"]}}',
                            'toolChoice: {"any": {}}  # must call save_recipe'], size=12)
text(s, L, 5.9, 5.8, 0.55, "Bedrock returns the tool's arguments; no free text is ever parsed.", size=14, color=GREY)
vline(s, 6.75, 1.9, 6.6)
rx7 = 7.1
mono(s, rx7, 1.9, R - rx7, "Fig. C — Enforced in `validate()`, real output")
hline(s, rx7, R, 2.17, CHAR, 1.25)
enf = [("Ingredient time", "34.0 → 30.5", "Snapped to the nearest transcript start"),
       ("Step end", "500 → 142", "Clamped to the video length"),
       ("Range", "250–200 → 200–250", "Low and high swapped"),
       ("Unit “glass”", "rejected", "Returned once as a tool error")]
for i, (k, v, why_) in enumerate(enf):
    y = 2.27 + i * 0.75
    text(s, rx7, y + 0.06, 2.0, 0.25, k, size=14, bold=True)
    text(s, rx7 + 2.1, y + 0.04, R - rx7 - 2.1, 0.28, v, size=14, bold=True, font=MONO,
         color=ORANGE if i == 0 else CHAR)
    text(s, rx7 + 2.1, y + 0.36, R - rx7 - 2.1, 0.25, why_, size=14, color=GREY)
    if i < len(enf) - 1:
        hline(s, rx7, R, y + 0.7)
code(s, rx7, 5.35, R - rx7, 1.25, ["Fix these problems and call save_recipe again:",
                                   "ingredient 1 (Water): unit must be one of",
                                   "['g', 'ml', 'tsp', 'tbsp', 'cup', 'pinch',",
                                   "'piece', 'count']"], size=12)
notes(s, "The prompt asks for ranges, real times and verbatim quotes, and the tool schema forces a fixed set of units through a forced tool call. "
         "But we do not trust the model, so validate checks everything in code: these before-and-after values are real outputs of our function on a deliberately bad draft. "
         "A cited time is snapped to a real transcript start, a step end is clamped to the video, and an unknown unit goes back to the model once as a tool error with this exact text. "
         "Snapping guarantees a real timestamp, not the right one, because narration and action are only loosely aligned.")

# ---------------------------------------------------------------- 08 dictionary
s = content_slide(8, "07 — Andaaz Dictionary", "Measure once, every recipe updates",
                  "backend/src/calibration.py and api.py, run locally; live app screenshot; ref 9.")
mono(s, L, 1.9, 6.3, "ఒక గిన్నె  /  oka ginne · phrase, Telugu", GREY, size=14, upper=False)
text(s, L, 2.27, 6.3, 0.45, "Her “one bowl” of jaggery", size=24, bold=True)
text(s, L, 2.8, 6.3, 0.3, "Measured once. Reused in every recipe she makes.", size=16, color=GREY)
mono(s, L, 3.25, 6.3, "Fig. A — `apply_calibrations()`, real output")
hline(s, L, 6.9, 3.5, CHAR, 1.25)
gx0, gx1, g0, g1 = L, 6.6, 150, 300
gxv = lambda g: gx0 + (g - g0) / (g1 - g0) * (gx1 - gx0)
mono(s, L, 3.6, 6.3, "Before   estimated, needs calibration")
rect(s, gxv(200), 3.86, gxv(250) - gxv(200), 0.34, outline=CHAR)
text(s, gxv(200) + 0.1, 3.92, 1.9, 0.25, "about 200-250 g", size=14)
mono(s, L, 4.3, 6.3, "After    calibrated")
rect(s, gxv(220) - 0.06, 4.56, 0.12, 0.34, fill=ORANGE)
text(s, gxv(220) + 0.2, 4.6, 3.6, 0.25, "220 g (calibrated for Ammamma)", size=14, bold=True)
hline(s, gx0, gx1, 5.02, CHAR, 1.0)
for g in (150, 200, 250, 300):
    vline(s, gxv(g), 4.97, 5.07, CHAR, 1.0)
    mono(s, gxv(g) - (0.45 if g == 300 else 0), 5.1, 0.45, f"{g}", align=PP_ALIGN.RIGHT if g == 300 else PP_ALIGN.LEFT)
mono(s, gxv(275) - 0.2, 5.1, 0.4, "g", upper=False)
mono(s, L, 5.45, 6.3, "Fig. B — The DynamoDB item, keyed per cook")
code(s, L, 5.72, 6.3, 0.95, ["pk COOK#c_4f16957231", "sk CAL#ఒక గిన్నె|jaggery   value \"220\"  unit \"g\""], size=13)
vline(s, 7.2, 1.9, 6.6)
mono(s, 7.55, 1.9, R - 7.55, "Fig. C — Live app, 220 g typed, not saved")
picture(s, os.path.join(ASSETS, "calibration-1440.png"), 7.55, 2.22, R - 7.55, 4.4, align="center")
notes(s, "The model can only estimate what one bowl means, so it gives a range and flags it. "
         "The family pours her bowl onto a scale once and saves it; the calibration is stored per cook, keyed by the normalised phrase and the ingredient, and applied when a recipe is read. "
         "The 220 grams here is the real output of our calibration code on the sample recipe; in the live app we opened the sheet and typed 220 but did not save, so the live data is unchanged.")

# ---------------------------------------------------------------- 09 results
s = content_slide(9, "08 — Results", "What we can measure today, and what waits",
                  "docs/RESEARCH.md section 5; docs/deck/results.json; curl timings 20 Dec 2026; refs 7, 8.")
m = RES["metrics"]
pr = (NOT_RUN if m["ingredient_precision"] is None or m["ingredient_recall"] is None
      else f"P {res(m['ingredient_precision'])} / R {res(m['ingredient_recall'])}")
metrics = [("Ingredients found", "Precision and recall vs a hand-written reference", pr),
           ("Steps covered", "Share of reference steps found", res(m["step_coverage"])),
           ("Timestamps", "Share within 5 s of the true moment", res(m["timestamp_within_5s"])),
           ("Range coverage", "Weighed amounts inside [low, high]", res(m["range_coverage"])),
           ("Hallucinations", "Items with no support in audio or frames", res(m["hallucinations_per_recipe"], "num")),
           ("Transcribe WER", "Word error rate on a hand-typed excerpt", res(m["transcribe_wer"]))]
for x, w, lab, col in [(L, 2.2, "Metric", GREY), (2.95, 3.3, "How measured", GREY), (6.4, 1.6, "Result", ORANGE)]:
    mono(s, x, 1.9, w, lab, col)
hline(s, L, 8.0, 2.17, CHAR, 1.25)
for i, (k, how, v) in enumerate(metrics):
    y = 2.25 + i * 0.7
    text(s, L, y + 0.08, 2.25, 0.55, k, size=14, bold=True)
    text(s, 2.95, y + 0.08, 3.3, 0.55, how, size=14, color=GREY)
    text(s, 6.4, y + 0.08, 1.6, 0.55, v, size=14, font=MONO, color=GREY if v == NOT_RUN else CHAR)
    if i < len(metrics) - 1:
        hline(s, L, 8.0, y + 0.66)
vline(s, 8.45, 1.9, 6.6)
rx9 = 8.8
mono(s, rx9, 1.9, R - rx9, "Fig. B — Live API, median of 5")
hline(s, rx9, R, 2.17, CHAR, 1.25)
for i, (route, ms) in enumerate(MEAS["api_latency_ms"].items()):
    y = 2.27 + i * 0.86
    text(s, rx9, y, 1.9, 0.5, f"{ms} ms", size=28, bold=True)
    text(s, rx9, y + 0.5, R - rx9, 0.25, route, size=12, font=MONO, color=GREY)
mono(s, rx9, 4.95, R - rx9, "Per recipe")
hline(s, rx9, R, 5.22, CHAR, 1.25)
cost = RES["cost_usd"]["per_recipe"]
text(s, rx9, 5.3, R - rx9, 0.6,
     [f"Upload to DONE: {res(RES['timings_sec']['upload_to_done'], 'sec')}",
      f"AWS cost: {'not measured yet' if cost is None else res(cost, 'usd')}"], size=14)
text(s, rx9, 6.0, R - rx9, 0.6, f"Warm GET calls from the team laptop, {MEAS['api_latency_at']}.", size=12, color=GREY)
notes(s, "Every quality metric on the left comes from our evaluation plan, and every cell says Not run yet, because the real clip has not gone through Transcribe and Bedrock. We will not show a number we did not measure. "
         "What we can measure today is the live read path: the median of five warm GET calls is about 110 to 130 milliseconds, including network from our laptop. "
         "Latency and cost per recipe fill in from results.json after the first successful run.")

# ---------------------------------------------------------------- 10 a real failure
s = content_slide(10, "09 — A real failure", "Our first real job failed in 0.4 seconds",
                  "Step Functions history and DynamoDB item JOB#j_dea7a10e1d; GET /jobs; api.py; infra/deploy-account.sh.")
mono(s, L, 1.9, 7.0, f"{FAILED['started_utc']} UTC · `{FAILED['job_id']}`")
text(s, L, 2.25, 7.0, 0.95, "Transcribe refused the job at StartTranscriptionJob, after 0.172 s", size=24, bold=True)
code(s, L, 3.3, 7.0, 1.0, [FAILED["error"], "The AWS Access Key Id needs a subscription for the",
                           "service (Service: Transcribe, Status Code: 403)"], size=12)
text(s, L, 4.42, 7.0, 0.5, "Cause: the new AWS account is not verified, so Transcribe and Bedrock refuse every call.",
     size=14, color=GREY)
mono(s, L, 5.05, 4.9, "Fig. A — What the family saw")
pw, ph = picture(s, os.path.join(ASSETS, "job-failed-message-1440.png"), L, 5.35, 4.5, 1.3)
text(s, L + pw + 0.25, 5.35, 7.6 - (L + pw + 0.25), 1.3,
     [[("Wrong cause shown: ", {"bold": True, "color": ORANGE}),
       ("every Transcribe error maps to the audio message.", {})]], size=14)
rect(s, 8.1, 1.75, R - 8.1, 4.9, fill=CHAR)
mono(s, 8.35, 1.95, 4.1, "What we did", ONDARK)
did = [("01", "Catch on every task: the job ends FAILED with its error stored, never stuck."),
       ("02", "CloudFront made optional, so the stack deploys on an unverified account."),
       ("03", "Plan B: deploy-account.sh checks Transcribe and Bedrock, then deploys elsewhere."),
       ("04", "A seeded recipe, so the demo never waits on a live run.")]
for i, (n_, t_) in enumerate(did):
    y = 2.4 + i * 0.98
    mono(s, 8.35, y + 0.02, 0.5, n_, ONDARK)
    text(s, 8.9, y, R - 8.9 - 0.25, 0.85, t_, size=14, color=IVORY)
notes(s, "This is a real failure from our own account, not a staged one: execution j_dea7a10e1d ran MarkTranscribing, then Transcribe refused StartTranscriptionJob with a 403 because the account is not verified yet, and the Catch sent it to MarkFailed in 0.4 seconds total. "
         "The app showed a friendly message, but the wrong one: our mapping sends every Transcribe error to the audio message, which we need to split. "
         "On the right is what we changed so this cannot sink the demo; a second real bug, Telugu text turning into question marks when sent through curl arguments on Windows, we fixed by sending request bodies from a file.")

# ---------------------------------------------------------------- 11 demo flow
s = content_slide(11, "10 — Demo flow", "The 2:50 video, beat by beat",
                  "demo/script.md, demo/aws-console-tabs.md; screenshots of the live app at 390 px.")
beats = [("0:00", "Her “thoda sa”", None, "Real clip: pending"),
         ("0:15", "Title card", None, "Grandma doesn't measure."),
         ("0:25", "Pick the video", ("home-390.png", {"bottom": 0.15}), None),
         ("0:55", "Behind the scenes", ("job-failed-390.png", {"bottom": 0.15}), None),
         ("1:15", "The recipe", ("recipe-390.png", {"bottom": 0.15}), None),
         ("1:50", "Measure it", ("calibration-390.png", {"top": 0.15}), None),
         ("2:20", "Her dictionary", ("dictionary-390.png", {"bottom": 0.15}), None),
         ("2:30", "AWS console", None, "5 tabs, Step Functions first")]
bw, bp = 1.4, 1.52
hline(s, L, R, 2.0, CHAR, 1.25)
for i, (t_, beat, img, ph_) in enumerate(beats):
    x = L + i * bp
    rect(s, x, 1.93, 0.14, 0.14, fill=ORANGE if i == 5 else CHAR)
    mono(s, x, 2.15, bw, t_, CHAR, size=14)
    text(s, x, 2.48, bw, 0.5, beat, size=14, bold=True)
    if img:
        picture(s, os.path.join(ASSETS, img[0]), x, 3.05, bw, 2.75, crop=img[1])
    elif i == 0 and CLIP_FRAME:
        picture(s, CLIP_FRAME, x, 3.05, bw, 2.75)
    else:
        rect(s, x, 3.05, bw, 2.6, outline=GREY, width=0.75, dash=True)
        mono(s, x + 0.12, 3.25, bw - 0.24, ph_, GREY, h=1.2)
text(s, L, 6.0, CW, 0.6,
     "Rule from the script: never depend on a live run. The 0:55 screen is shown here on a real failed job.",
     size=14, color=GREY)
notes(s, "The video follows demo/script.md: real footage of the cook saying thoda sa, the title, picking the video, about twenty seconds of the live pipeline, then the finished recipe. "
         "The climax at 1:50 is the calibration: she pours her thoda sa into a measuring spoon once and every recipe updates. "
         "It ends on the AWS console tabs; every recipe shown is produced before recording, so nothing depends on a live run.")

# ---------------------------------------------------------------- 12 AI tools, roadmap, close
s = content_slide(12, "11 — AI tools and next steps", "Which AI did what, and what comes next",
                  "README.md (AI tools used); docs/RESEARCH.md section 6 (limitations).")
mono(s, L, 1.9, 6.8, "AI tools used")
hline(s, L, 7.4, 2.17, CHAR, 1.25)
tools = [("Claude Code", "Build time: code, infra, docs and this deck, directed and reviewed by the team."),
         ("Bedrock, Nova 2 Lite", "Run time: reads transcript and frames, fills the save_recipe tool."),
         ("Amazon Transcribe", "Run time: speech to words with timestamps.")]
for i, (k, v) in enumerate(tools):
    y = 2.25 + i * 0.78
    text(s, L, y + 0.08, 2.2, 0.55, k, size=14, bold=True)
    text(s, 2.95, y + 0.08, 4.45, 0.55, v, size=14, color=GREY)
    if i < len(tools) - 1:
        hline(s, L, 7.4, y + 0.72)
vline(s, 7.85, 1.9, 4.75)
mono(s, 8.2, 1.9, R - 8.2, "Next")
hline(s, 8.2, R, 2.17, CHAR, 1.25)
nxt = [("01", "Run the evaluation on the real clip and 3–5 family videos."),
       ("02", "Check each quote against the transcript."),
       ("03", "Private family books with Amazon Cognito.")]
for i, (n_, t_) in enumerate(nxt):
    y = 2.27 + i * 0.78
    mono(s, 8.2, y + 0.03, 0.5, n_, CHAR, size=14)
    text(s, 8.75, y, R - 8.75, 0.6, t_, size=14)
rect(s, 0, 5.05, SW, 1.55, fill=CHAR)
text(s, L, 5.28, CW, 1.1,
     ["Every family has a recipe nobody wrote down.", [("Andaaz writes ", {}), ("it.", {"color": ORANGE})]],
     size=28, bold=True, color=IVORY)
notes(s, "We built Andaaz with Claude Code as a coding assistant; at run time the product uses Amazon Transcribe for speech and Amazon Bedrock with Nova 2 Lite for the recipe. "
         "Next we run the evaluation on real family videos, check every quote against the transcript, and make family books private with Cognito, because today the family code is a shared secret. "
         "Every family has a recipe nobody wrote down. Andaaz writes it.")

# ---------------------------------------------------------------- 13 references (hidden)
s = new_slide()
header(s, "Appendix — References")
title(s, "References")
footer(s, "web-verified; full list of 21 sources in docs/RESEARCH.md, section 7.", "Appendix")
refs = [  # numbering matches the slide citations; details web-verified in docs/RESEARCH.md section 7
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
colx = [L, 6.933]
vline(s, 6.667, 1.85, 6.6)
for i, ref in enumerate(refs):
    c, k = divmod(i, 5)
    x, y = colx[c], 1.85 + k * 0.95
    mono(s, x, y + 0.02, 0.5, f"{i + 1:02d}", ORANGE)
    text(s, x + 0.55, y, 5.25, 0.85, ref, size=12)
    if k < 4:
        hline(s, x, x + 5.8, y + 0.89)
s._element.set("show", "0")
notes(s, "Hidden appendix slide with full references for the papers and AWS documentation cited in the deck footers.")

for sl in prs.slides:
    fade(sl)
prs.save(OUT)
print("wrote", OUT)


# ---------------------------------------------------------------- audit
FONTS = {(SANS, False): "arial.ttf", (SANS, True): "arialbd.ttf",
         (MONO, False): "cour.ttf", (MONO, True): "courbd.ttf"}
_cache = {}


def _font(name, bold, size_pt):
    key = (name, bold, size_pt)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join("C:/Windows/Fonts", FONTS[(name, bold)]), size_pt * 10)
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
    name, bold = f0.name, any(bool(r.font.bold) for r in runs)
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


def _bbox(sh):
    return tuple(Emu(v).inches for v in (sh.left, sh.top, sh.width, sh.height))


def audit(path_):
    deck = Presentation(path_)
    problems = []
    visible = [sl for sl in deck.slides if sl._element.get("show") != "0"]
    hidden = [sl for sl in deck.slides if sl._element.get("show") == "0"]
    if (len(visible), len(hidden)) != (TOTAL, 1):
        problems.append(f"slide count visible={len(visible)} hidden={len(hidden)}")
    for idx, sl in enumerate(deck.slides, 1):
        is_hidden = sl._element.get("show") == "0"
        xml = etree.tostring(sl._element).decode()
        for v in set(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', xml)):
            if v.upper() not in PALETTE:
                problems.append(f"slide {idx}: colour {v} not in palette")
        if "schemeClr" in xml:
            problems.append(f"slide {idx}: theme colour reference left in a shape")
        if "<p:transition" not in xml:
            problems.append(f"slide {idx}: no fade transition")
        if not sl.has_notes_slide or len(sl.notes_slide.notes_text_frame.text.strip()) < 40:
            problems.append(f"slide {idx}: missing speaker notes")
        orange = sum(ORANGE in etree.tostring(sh._element).decode() for sh in sl.shapes)
        if not is_hidden and orange > 3:
            problems.append(f"slide {idx}: {orange} orange elements (max 3)")
        frames = [_bbox(sh) for sh in sl.shapes if sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE]
        for sh in sl.shapes:
            x, y, w, h = _bbox(sh)
            if x < -0.001 or y < -0.001 or x + w > SW + 0.001 or y + h > SH + 0.001:
                problems.append(f"slide {idx}: shape '{sh.name}' outside slide ({x:.2f},{y:.2f},{w:.2f},{h:.2f})")
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                if not any(fx - 0.01 <= x and fy - 0.01 <= y and x + w <= fx + fw + 0.01 and y + h <= fy + fh + 0.01
                           for fx, fy, fw, fh in frames):
                    problems.append(f"slide {idx}: picture '{sh.name}' is not inside a frame")
                if y < 1.7 or y + h > 6.75:
                    problems.append(f"slide {idx}: picture '{sh.name}' leaves the content area")
            if not sh.has_text_frame or not sh.text_frame.text.strip():
                continue
            total, over = 0.0, False
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if not r.text.strip():
                        continue
                    pt = r.font.size.pt
                    caption_ok = r.font.name == MONO or str(r.font.color.rgb) in (GREY, ONDARK) or is_hidden
                    if pt < 12 or (pt < 14 and not caption_ok):
                        problems.append(f"slide {idx}: {pt}pt {r.font.name} text below the floor: '{r.text[:30]}'")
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
