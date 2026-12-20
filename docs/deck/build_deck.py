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
OUT = os.path.join(HERE, "Andaaz-deck.pptx")

IVORY, CHAR, GREY, HAIR = "F3EFE6", "151515", "7A756B", "C9C3B6"
ORANGE, ONDARK, DRULE = "E8572A", "A9A398", "3A3935"
PALETTE = {IVORY, CHAR, GREY, HAIR, ORANGE, ONDARK, DRULE}
SANS, MONO = "Arial", "Courier New"
SW, SH = 13.333, 7.5
L, R = 0.6, 12.733          # outer margins
CW = R - L                  # content width
TOTAL = 10                  # visible slides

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
    text(s, L, 6.9, 10.2, 0.25, "Sources: " + sources, size=10, color=GREY)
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


# ---------------------------------------------------------------- 01 cover
s = new_slide(CHAR)
mono(s, L, 0.28, 8, "Team Andaaz / AWS x WeMakeDevs Winter Hacks", ONDARK)
mono(s, R - 3, 0.28, 3, "December 2026", ONDARK, align=PP_ALIGN.RIGHT)
hline(s, L, R, 0.62, DRULE)
text(s, L, 1.05, 7.8, 2.2, [[("Andaaz", {}), (".", {"color": ORANGE})]], size=130, bold=True, color=IVORY)
mono(s, L, 3.55, 6, "an · daaz  /  noun", ONDARK, size=14, upper=False)
text(s, L, 3.95, 7.2, 0.95, "Estimate; the measure of a cook's hand.", size=26, bold=True, color=IVORY)
text(s, L, 4.6, 7.2, 0.3, "Hindi and Urdu, said of anything done by feel.", size=13, color=ONDARK)
vline(s, 8.6, 1.3, 5.4, DRULE)
mono(s, 9.0, 1.35, 3.7, "What it does", ONDARK)
text(s, 9.0, 1.7, 3.733, 2.3,
     "Andaaz turns a phone video of an elder cooking and talking into a written recipe, "
     "with every step tied to the second it happened and every vague measure kept honest.",
     size=17, color=IVORY)
text(s, 9.0, 4.45, 3.733, 0.6, "Grandma doesn't measure.\nAndaaz does.", size=14, bold=True, color=ONDARK)
hline(s, L, R, 5.85, DRULE)
credits = [("Nikhil Mamilla", "Contracts, infrastructure, backend"),
           ("Mukundh Dubasi", "Frontend, demo"),
           ("Built on AWS", "9 services, region ap-south-1"),
           ("Four languages", "Telugu, Hindi, Tamil, Indian English"),
           ("Winter Hacks 2026", "AWS x WeMakeDevs")]
for i, (name, role) in enumerate(credits):
    x = L + i * 2.45
    text(s, x, 6.0, 2.25, 0.25, name, size=12, bold=True, color=IVORY)
    text(s, x, 6.3, 2.25, 0.45, role, size=11, color=ONDARK)
notes(s, "Andaaz is Hindi and Urdu for an estimate, the measure of a cook's hand. "
         "Our grandmothers cook by feel, and their recipes disappear with them. "
         "Andaaz turns a phone video of an elder cooking into a recipe that is honest about what was said and when.")

# ---------------------------------------------------------------- 02 problem
s = content_slide(2, "01 — Problem", "Ammamma's recipe has no grams in it",
                  "phrases are illustrative examples of home-kitchen speech; no survey data is claimed.")
clips = [("Clipping 01 — Hindi", "“Ek chutki haldi.”", "A pinch of turmeric. Whose fingers?"),
         ("Clipping 02 — Telugu", "“Oka ginne biyyam.”", "One bowl of rice. Which bowl?"),
         ("Clipping 03 — Tamil", "“Konjam uppu podu.”", "Add a little salt. How little?"),
         ("Clipping 04 — Indian English", "“Cook until it smells right.”", "A cue from the nose, not a time.")]
for i, (lab, quote, gloss) in enumerate(clips):
    y = 1.85 + i * 1.2
    mono(s, L, y, 7.4, lab)
    text(s, L, y + 0.24, 7.6, 0.42, quote, size=22, bold=True)
    text(s, L, y + 0.7, 7.6, 0.25, gloss, size=12, color=GREY)
    if i < len(clips) - 1:
        hline(s, L, 8.2, y + 1.08)
rect(s, 8.733, 1.75, 4.0, 4.9, fill=CHAR)
mono(s, 9.05, 1.95, 3.5, "Fig. A — The written record", ONDARK)
text(s, 9.05, 2.35, 3.4, 2.9, "0", size=180, bold=True, color=ORANGE, line=0.8)
text(s, 9.05, 4.75, 3.4, 0.62, "grams written down in Ammamma's recipe", size=18, bold=True, color=IVORY)
text(s, 9.05, 5.5, 3.4, 0.4, "An illustration of the problem, not a measured statistic.", size=11, color=ONDARK)
notes(s, "Home recipes are spoken, not written, and they are full of vague measures: a pinch, one bowl, a little, until it smells right. "
         "They come in Telugu, Hindi, Tamil and Indian English, often mixed in one sentence. "
         "Writing them down by hand loses either the precision or the cook's voice; Andaaz keeps both. "
         "CHECK BEFORE PRESENTING: the Tamil and Telugu phrases on this slide are illustrative and still need a native-speaker check.")

# ---------------------------------------------------------------- 03 related work
s = content_slide(3, "02 — Related work", "Prior work leaves out the cook's measures",
                  "references 1–6 (appendix). Each work is summarised by its primary task only.")
works = [("YouCook2", "AAAI 2018"), ("HowTo100M", "ICCV 2019"), ("EPIC-Kitchens", "ECCV 2018"),
         ("Inverse Cooking", "CVPR 2019"), ("Whisper", "ICML 2023"), ("Vistaar", "Interspeech 2023"),
         ("Andaaz", "This work")]
rows = ["Input", "Language", "Output", "Time-grounded", "Vague quantities"]
cells = [
    ["YouTube cooking video", "English", "Procedure segments with captions", "Yes, segment boundaries", "Not addressed"],
    ["Narrated how-to video", "English narration", "Video–text embedding", "Clip-level, via subtitles", "Not addressed"],
    ["Egocentric kitchen video", "Several, translated to English", "Action segments (verb, noun)", "Yes, action start and end", "Not addressed"],
    ["One food image", "English recipes", "Ingredients and instructions", "No, single image", "Quantities not predicted"],
    ["Audio", "Multilingual", "Transcript", "Segment timestamps", "Out of scope"],
    ["Audio", "Indian languages", "ASR benchmark and models", "Not the focus", "Out of scope"],
    ["Home cooking video with speech", "Telugu, Hindi, Tamil, Indian English", "Structured recipe in the cook's words",
     "Every item, to the second and frame", "Ranges, confidence, per-cook calibration"],
]
x0, colw, rowh, ytop = 2.3, (R - 2.3) / 7, 0.78, 2.65
for j, (name, venue) in enumerate(works):
    x = x0 + j * colw
    last = j == len(works) - 1
    if last:
        rect(s, x, 1.75, colw, 0.83, fill=ORANGE)
    mono(s, x + 0.08, 1.8, colw - 0.16, name, CHAR, h=0.36)
    mono(s, x + 0.08, 2.18, colw - 0.16, venue, CHAR if last else GREY, h=0.36)
    for i, val in enumerate(cells[j]):
        text(s, x + 0.08, ytop + i * rowh + 0.07, colw - 0.16, rowh - 0.1, val, size=11, bold=last)
hline(s, L, R, 2.6, CHAR, 1.25)
for i, lab in enumerate(rows):
    y = ytop + i * rowh
    mono(s, L, y + 0.08, 1.6, lab, h=0.4)
    if i < len(rows) - 1:
        hline(s, L, R, y + rowh)
notes(s, "Cooking-video research such as YouCook2 and EPIC-Kitchens grounds procedures in time, but in English and without quantities. "
         "Inverse Cooking writes recipes from a single image and does not predict amounts. "
         "Whisper and Vistaar give us speech recognition, including Indian languages, but not recipes. "
         "Andaaz combines these: Indian-language speech, time-grounded steps, and honest ranges calibrated per cook.")

# ---------------------------------------------------------------- 04 architecture
s = content_slide(4, "03 — Architecture", "Five layers, one SAM template, on AWS",
                  "Andaaz SAM template and contracts/SPEC.md; region ap-south-1.")
cols = [("Client", ["React app, hosted on S3 (CloudFront once verified)",
                    "Browser extracts 1 frame every 5 s, max 30, at 640 px",
                    "Live “Behind the scenes” progress panel"]),
        ("Ingest", ["S3 presigned PUT, video up to 4 min / 150 MB",
                    "HTTP API on API Gateway, with 8 routes",
                    "Lambda (Python) starts the execution"]),
        ("Orchestrate", ["Step Functions Standard state machine",
                         "Transcribe wait-and-poll loop",
                         "Every state writes a progress event"]),
        ("Understand", ["Amazon Transcribe: te-IN, hi-IN, ta-IN, en-IN, word timestamps",
                        "Amazon Bedrock Converse, Amazon Nova 2 Lite",
                        "Transcript + up to 20 frames, forced tool call"]),
        ("Store", ["DynamoDB: recipes, progress events, calibrations",
                   "Stored recipe is never rewritten by a calibration",
                   "6 statuses, QUEUED to DONE or FAILED"])]
gap = 0.45
cw = (CW - 4 * gap) / 5
for i, (head, items) in enumerate(cols):
    x = L + i * (cw + gap)
    mono(s, x, 1.95, cw, f"{i + 1:02d}")
    text(s, x, 2.2, cw, 0.35, head, size=16, bold=True)
    hline(s, x, x + cw, 2.62, CHAR, 1.25)
    for k, it in enumerate(items):
        y = 2.72 + k * 0.82
        text(s, x, y, cw, 0.72, it, size=12)
        if k < len(items) - 1:
            hline(s, x, x + cw, y + 0.77)
    if i < len(cols) - 1:
        nx = x + cw + gap
        line(s, x + cw + (0.19 if i == 3 else 0.05), 2.38, nx - (0.19 if i == 2 else 0.05), 2.38, CHAR, 1.0, arrow=True)
ux = L + 3 * (cw + gap)
rect(s, ux - 0.15, 1.8, cw + 0.3, 3.25, outline=ORANGE, width=1.5)
hline(s, L, R, 5.62)
mono(s, L, 5.78, 1.6, "Read path")
text(s, 2.3, 5.75, 10.4, 0.45,
     "Client ← API Gateway ← Lambda ← DynamoDB. Calibrations are applied at read time; video and frames come back as presigned S3 URLs.",
     size=12)
mono(s, L, 6.4, 9, "Fig. 03 / Architecture — one SAM template, region ap-south-1")
notes(s, "The browser does the cheap work: it samples one frame every five seconds and uploads the video straight to S3 with a presigned URL. "
         "API Gateway and Lambda start a Step Functions execution. "
         "The orange column is where understanding happens: Transcribe for speech, Bedrock with Amazon Nova 2 Lite for the recipe. "
         "Everything lands in DynamoDB, and calibrations are applied only when a recipe is read.")

# ---------------------------------------------------------------- 05 pipeline
s = content_slide(5, "04 — Pipeline", "The pipeline waits, polls and retries once",
                  "Andaaz Step Functions definition; AWS Step Functions and Amazon Transcribe docs (refs 7, 10).")
steps = [("Start transcription", "StartTranscriptionJob in te-IN, hi-IN, ta-IN or en-IN, with word timestamps"),
         ("Wait", "A Wait state pauses for 5 seconds"),
         ("Poll", "GetTranscriptionJob reads the job status"),
         ("Choice", "COMPLETED moves on; FAILED stops; anything else loops back"),
         ("Build recipe", "Bedrock Converse on the transcript and up to 20 frames"),
         ("Save", "Recipe written to DynamoDB; status DONE")]
gap = 0.3
cw = (CW - 5 * gap) / 6
xs = [L + i * (cw + gap) for i in range(6)]
for i, (name, desc) in enumerate(steps):
    x = xs[i]
    text(s, x, 1.7, cw, 2.0, str(i + 1), size=150, bold=True, color=ORANGE if i == 4 else CHAR, line=0.8)
    hline(s, x, x + cw, 3.85, CHAR, 1.25)
    text(s, x, 3.95, cw, 0.3, name, size=14, bold=True)
    text(s, x, 4.3, cw, 0.85, desc, size=12, color=GREY)
    if i < 5:
        line(s, x + cw + 0.04, 4.1, xs[i + 1] - 0.04, 4.1, CHAR, 1.0, arrow=True)
path(s, [(xs[3] + 0.3, 5.25), (xs[3] + 0.3, 5.6), (xs[1] + 0.3, 5.6), (xs[1] + 0.3, 5.0)])
mono(s, xs[1] + 0.45, 5.72, 3.9, "Not completed: wait 5 s, poll again")
path(s, [(xs[4] + 0.3, 5.0), (xs[4] + 0.3, 5.6), (xs[4] + 1.4, 5.6), (xs[4] + 1.4, 5.0)])
mono(s, xs[4] + 0.3, 5.72, R - xs[4] - 0.3, "Malformed output: 1 retry as a tool error, else FAILED", h=0.38)
hline(s, L, R, 6.25)
mono(s, L, 6.35, CW, "Status   QUEUED → TRANSCRIBING → UNDERSTANDING → SAVING → DONE | FAILED")
notes(s, "This is the Step Functions Standard workflow. "
         "We start a Transcribe job, wait five seconds, poll, and loop until it completes; that is the dashed orange loop. "
         "Then one Lambda calls Bedrock and one saves the recipe. "
         "If the model's output is malformed, it gets one corrected attempt; otherwise the job fails with a friendly message.")

# ---------------------------------------------------------------- 06 grounding
s = content_slide(6, "05 — Grounding", "The model proposes; code enforces",
                  "Andaaz BuildRecipe Lambda; Amazon Bedrock Converse tool use (ref 8).")
mono(s, L, 1.9, 4.0, "Fig. A — Invented timestamps")
text(s, L, 2.2, 4.0, 2.7, "0", size=200, bold=True, color=ORANGE, line=0.8)
text(s, L, 4.6, 4.0, 0.3, "cited times left unsnapped", size=16, bold=True)
text(s, L, 5.0, 4.0, 0.65,
     "Every second the model cites is moved to the nearest real transcript segment and frame.",
     size=12, color=GREY)
vline(s, 5.0, 1.9, 6.55)
rx, lw, dx = 5.4, 1.9, 7.4


def ruled(s, y, label, items):
    mono(s, rx, y, R - rx, label)
    hline(s, rx, R, y + 0.23, CHAR, 1.25)
    for i, (k, v) in enumerate(items):
        ry = y + 0.3 + i * 0.4
        text(s, rx, ry + 0.07, lw, 0.25, k, size=12, bold=True)
        text(s, dx, ry + 0.07, R - dx, 0.25, v, size=12)
        if i < len(items) - 1:
            hline(s, rx, R, ry + 0.38)


ruled(s, 1.85, "Fig. B — Enforced in code", [
    ("Fixed units", "Every unit comes from a fixed enum"),
    ("Valid ranges", "Low must be ≤ high, or the output is rejected"),
    ("Display text", "Quantity text is built by code, never by the model"),
    ("Vague phrases", "Forced to “estimated, needs calibration”"),
    ("Snapped times", "Each cited time snaps to the nearest transcript segment"),
    ("Real frames", "Nearest real frame chosen for every ingredient and step"),
    ("One retry", "Malformed output returns once as a tool error, then fails"),
])
ruled(s, 5.1, "Fig. C — Requested in the prompt", [
    ("Own words", "Keep the cook's phrase as a quote, in her language"),
    ("Ranges", "Give each quantity as a range with a confidence"),
    ("Citations", "Cite the second each item was said or shown"),
])
notes(s, "We do not trust the model to be honest about quantities or time, so we check it in code. "
         "Units come from a fixed list, ranges must be valid, and the display text is written by code. "
         "Every timestamp the model cites is snapped to a real transcript segment and a real frame. "
         "The prompt asks for quotes, ranges and citations; the code makes sure what comes back is grounded.")

# ---------------------------------------------------------------- 07 dictionary
s = content_slide(7, "06 — Andaaz Dictionary", "Calibrate once, read it everywhere",
                  "contracts/SPEC.md, routes 7 and 8. The amounts shown are an example.")
mono(s, L, 1.85, 5.8, "tho · da sa  /  phrase, Hindi", GREY, size=14, upper=False)
text(s, L, 2.2, 5.8, 0.5, "Ammamma's “thoda sa” of salt", size=26, bold=True)
text(s, L, 2.8, 5.8, 0.42, "One cook, one phrase, one ingredient. Calibrated by her family once.", size=12, color=GREY)
mono(s, L, 3.9, 5.8, "Fig. A — Before and after calibration")
hline(s, L, 6.4, 4.13, CHAR, 1.25)


def tsp(v):
    return L + v / 0.75 * (6.4 - L)


mono(s, L, 4.25, 5.8, "Before   estimated, needs calibration")
rect(s, tsp(0.125), 4.5, tsp(0.5) - tsp(0.125), 0.32, outline=CHAR)
text(s, tsp(0.125) + 0.1, 4.56, 2.5, 0.22, "1/8 – 1/2 tsp", size=11)
mono(s, L, 4.95, 5.8, "After    calibrated")
rect(s, tsp(0.25) - 0.06, 5.2, 0.12, 0.32, fill=ORANGE)
text(s, tsp(0.25) + 0.18, 5.24, 2.0, 0.25, "1/4 tsp", size=13, bold=True)
hline(s, L, 6.4, 5.75, CHAR, 1.0)
for v, lab in [(0, "0"), (0.125, "1/8"), (0.25, "1/4"), (0.5, "1/2"), (0.75, "3/4")]:
    x = tsp(v)
    vline(s, x, 5.7, 5.8, CHAR, 1.0)
    if v < 0.75:
        mono(s, x, 5.86, 0.6, lab)
mono(s, 5.6, 5.86, 0.8, "tsp", align=PP_ALIGN.RIGHT, upper=False)
vline(s, 6.9, 1.85, 6.55)
mono(s, 7.3, 1.85, R - 7.3, "Fig. B — Where the calibration lives")
hline(s, 7.3, R, 2.45, CHAR, 1.25)
tl = [("Model estimates", "“Thoda sa” namak becomes 1/8 to 1/2 tsp, needs calibration"),
      ("Family calibrates", "Ammamma's “thoda sa” of salt = 1/4 tsp, saved once"),
      ("Recipes read it", "Applied at read time to every recipe she made")]
for i, (k, v) in enumerate(tl):
    x = 7.3 + i * 1.85
    rect(s, x, 2.38, 0.14, 0.14, fill=ORANGE if i == 0 else CHAR)
    text(s, x, 2.7, 1.7, 0.45, k, size=13, bold=True)
    text(s, x, 3.2, 1.7, 1.05, v, size=12, color=GREY)
hline(s, 7.3, R, 4.45)
text(s, 7.3, 4.6, R - 7.3, 0.95,
     "The stored recipe never changes. Calibrations are applied when a recipe is read, so the family can correct them at any time.",
     size=15)
mono(s, 7.3, 5.75, R - 7.3, "Key   (cook, phrase, ingredient) → measured amount", h=0.38)
notes(s, "This is the idea we are proudest of. The model can only estimate what thoda sa means, so it gives a range and flags it. "
         "The family calibrates it once: Ammamma's thoda sa of salt is a quarter teaspoon. "
         "That calibration is applied at read time to every recipe she has recorded, so nothing is rewritten and it can always be corrected.")

# ---------------------------------------------------------------- 08 evaluation
s = content_slide(8, "07 — Evaluation plan", "Seven measures, before any claim",
                  "Andaaz evaluation plan. No results are reported until the runs exist.")
cx = [(L, 0.45, "#"), (1.05, 2.25, "Metric"), (3.45, 3.55, "How measured"), (7.15, 1.35, "Target"), (8.6, 0.7, "Result")]
for x, w, lab in cx:
    mono(s, x, 1.85, w, lab, ORANGE if lab == "Result" else GREY)
hline(s, L, 9.3, 2.1, CHAR, 1.25)
metrics = [("Ingredient precision and recall", "Match predicted ingredients to a hand-written reference recipe per video", "Report both"),
           ("Step coverage and order", "Share of reference steps found, and agreement of their order", "All steps, in order"),
           ("Timestamp grounding", "Share of cited times within 5 s of the true moment", "Within 5 s"),
           ("Range coverage", "Share of true amounts that fall inside the predicted range", "Contain truth, stay narrow"),
           ("Hallucination rate", "Items with no support in the transcript or the frames", "Near zero"),
           ("Transcribe WER", "Word error rate on kitchen audio, per language", "Report per language"),
           ("Latency and cost", "Time from upload to DONE; AWS cost per recipe", "Report per recipe")]
for i, (m, how, tgt) in enumerate(metrics):
    y = 2.18 + i * 0.62
    mono(s, L, y + 0.05, 0.45, f"{i + 1:02d}")
    text(s, 1.05, y + 0.03, 2.25, 0.5, m, size=13, bold=True)
    text(s, 3.45, y + 0.04, 3.55, 0.5, how, size=12)
    text(s, 7.15, y + 0.04, 1.35, 0.5, tgt, size=12, color=GREY)
    mono(s, 8.6, y + 0.05, 0.7, "TBD")
    if i < len(metrics) - 1:
        hline(s, L, 9.3, y + 0.6)
rect(s, 9.75, 1.85, R - 9.75, 2.3, fill=CHAR)
mono(s, 9.95, 2.0, 2.6, "Status", ONDARK)
text(s, 9.95, 2.25, 2.6, 0.4, "Not run yet", size=20, bold=True, color=IVORY)
text(s, 9.95, 2.75, 2.6, 1.25,
     "Bedrock and Transcribe are on hold while AWS verifies the new account. Every result stays TBD until a real run exists.",
     size=12, color=ONDARK)
mono(s, 9.75, 4.45, R - 9.75, "Dataset")
hline(s, 9.75, R, 4.68, CHAR, 1.25)
text(s, 9.75, 4.78, R - 9.75, 1.1,
     "20+ family cooking videos across four languages, each with a hand-written reference recipe and timestamps.",
     size=12)
notes(s, "We have not run the evaluation yet, because AWS still has Bedrock and Transcribe on hold for our new account, so every result says TBD. "
         "The plan measures what matters for trust: did we find the ingredients and steps, are the timestamps real, "
         "and does the true amount fall inside our range. We also track speech error rate, latency and cost per recipe.")

# ---------------------------------------------------------------- 09 AWS usage
s = content_slide(9, "08 — AWS usage", "Nine AWS services around one state machine",
                  "Andaaz SAM template; AWS service documentation (refs 7–10).")
grid = [[("Amazon S3", "Video, frames and the web app; presigned PUT and GET"),
         ("Amazon API Gateway", "HTTP API with 8 routes"),
         ("AWS Lambda", "Python handlers behind the API and the state machine")],
        [("Amazon Transcribe", "te-IN, hi-IN, ta-IN, en-IN, word-level timestamps"),
         ("AWS Step Functions", "Standard workflow: transcribe, wait, poll, build, save. Every state reports progress."),
         ("Amazon Bedrock", "Converse API, Amazon Nova 2 Lite, forced tool call")],
        [("Amazon DynamoDB", "Recipes, progress events, calibrations"),
         ("Amazon CloudFront", "HTTPS delivery of the app, once the account is verified"),
         ("AWS CloudFormation (SAM)", "The whole stack in one template")]]
g = 0.25
gw, gh = (CW - 2 * g) / 3, (6.6 - 1.85 - 2 * g) / 3
n = 0
for r_, row in enumerate(grid):
    for c_, (name, role) in enumerate(row):
        x, y = L + c_ * (gw + g), 1.85 + r_ * (gh + g)
        centre = (r_, c_) == (1, 1)
        if centre:
            rect(s, x, y, gw, gh, fill=CHAR)
        else:
            n += 1
            rect(s, x, y, gw, gh, outline=ORANGE if name == "Amazon Bedrock" else CHAR,
                 width=1.5 if name == "Amazon Bedrock" else 0.75)
        mono(s, x + 0.2, y + 0.15, gw - 0.4, "Centre" if centre else f"{n:02d}", ONDARK if centre else GREY)
        text(s, x + 0.2, y + 0.4, gw - 0.4, 0.3, name, size=16, bold=True, color=IVORY if centre else CHAR)
        text(s, x + 0.2, y + 0.78, gw - 0.4, 0.55, role, size=12, color=ONDARK if centre else GREY)
cy = 1.85 + gh + g + gh / 2
line(s, L + gw, cy, L + gw + g, cy, ORANGE, 1.5)
line(s, L + 2 * gw + g, cy, L + 2 * (gw + g), cy, ORANGE, 1.5)
notes(s, "Andaaz uses nine AWS services, all deployed from one SAM template. "
         "Step Functions sits in the middle and coordinates the work. "
         "The two orange links are the critical path: Transcribe turns speech into timed text, and Bedrock with Amazon Nova 2 Lite turns text and frames into a grounded recipe.")

# ---------------------------------------------------------------- 10 closing
s = content_slide(10, "09 — Impact and roadmap", "What works today, and what comes next",
                  "Andaaz roadmap; counts taken from the deployed stack.")
stats = [("4", "languages: Telugu, Hindi, Tamil, Indian English"), ("9", "AWS services in one stack"),
         ("1", "SAM template deploys all of it")]
for i, (num, lab) in enumerate(stats):
    x = L + i * 2.9
    if i:
        vline(s, x - 0.3, 1.9, 3.35)
    text(s, x, 1.8, 2.5, 1.05, num, size=72, bold=True, line=0.85)
    text(s, x, 2.9, 2.5, 0.45, lab, size=12, color=GREY)
vline(s, 9.0, 1.9, 3.35)
mono(s, 9.3, 1.9, R - 9.3, "Impact")
text(s, 9.3, 2.18, R - 9.3, 1.15,
     "A family keeps an elder's recipe in her own voice, with honest measures, while she can still show them.",
     size=13)
mono(s, L, 3.55, 6, "Fig. A — Roadmap")
hline(s, L, R, 3.95, CHAR, 1.25)
road = [("Evaluation", "Run the plan on 20+ family videos"),
        ("Kitchen mode", "Amazon Polly reads each step aloud"),
        ("Vessel calibration", "“Her katori is 180 ml”"),
        ("Private family books", "Amazon Cognito sign-in per family"),
        ("More languages", "Kannada, Malayalam, Marathi, Bengali, Gujarati")]
for i, (k, v) in enumerate(road):
    x = L + i * 2.45
    rect(s, x, 3.88, 0.14, 0.14, fill=ORANGE if i == 0 else CHAR)
    text(s, x, 4.15, 2.25, 0.25, k, size=13, bold=True)
    text(s, x, 4.45, 2.25, 0.75, v, size=11, color=GREY)
rect(s, 0, 5.4, SW, 1.2, fill=CHAR)
text(s, L, 5.56, CW, 0.9,
     ["Every family has a recipe nobody wrote down.", [("Andaaz writes ", {}), ("it.", {"color": ORANGE})]],
     size=26, bold=True, color=IVORY)
notes(s, "Today Andaaz handles four languages on nine AWS services, deployed from one template. "
         "Next we run the evaluation on real family videos, add a read-aloud kitchen mode with Polly, calibrate vessels, "
         "make family books private with Cognito, and add more Indian languages. "
         "Every family has a recipe nobody wrote down. Andaaz writes it.")

# ---------------------------------------------------------------- 11 references (hidden)
s = new_slide()
header(s, "Appendix — References")
title(s, "References")
footer(s, "all entries web-verified; the full list of 21 sources is in docs/RESEARCH.md, section 7.", "Appendix")
refs = [  # same numbering as the slide citations; details web-verified in docs/RESEARCH.md section 7
    "Zhou, Xu, Corso. Towards Automatic Learning of Procedures from Web Instructional Videos (YouCook2). AAAI 2018. arxiv.org/abs/1703.09788",
    "Miech, Zhukov, Alayrac, Tapaswi, Laptev, Sivic. HowTo100M: Learning a Text-Video Embedding by Watching Hundred Million Narrated Video Clips. ICCV 2019. arxiv.org/abs/1906.03327",
    "Damen et al. Scaling Egocentric Vision: The EPIC-KITCHENS Dataset. ECCV 2018. arxiv.org/abs/1804.02748",
    "Salvador, Drozdzal, Giró-i-Nieto, Romero. Inverse Cooking: Recipe Generation from Food Images. CVPR 2019. arxiv.org/abs/1812.06164",
    "Radford, Kim, Xu, Brockman, McLeavey, Sutskever. Robust Speech Recognition via Large-Scale Weak Supervision (Whisper). ICML 2023, PMLR 202. proceedings.mlr.press/v202/radford23a.html",
    "Bhogale, Sundaresan, Raman, Javed, Khapra, Kumar. Vistaar: Diverse Benchmarks and Training Sets for Indian Language ASR. Interspeech 2023. arxiv.org/abs/2305.15386",
    "AWS. Amazon Transcribe Developer Guide: Supported languages. docs.aws.amazon.com / transcribe / supported-languages",
    "AWS. Amazon Bedrock API Reference: ToolChoice (Converse). docs.aws.amazon.com / bedrock / API_runtime_ToolChoice",
    "AWS. Amazon Bedrock User Guide: Nova 2 Lite model card. docs.aws.amazon.com / bedrock / model-card-amazon-nova-2-lite",
    "AWS. AWS Step Functions Developer Guide: AWS SDK service integrations. docs.aws.amazon.com / step-functions / supported-services-awssdk",
]
colx = [L, 6.933]
vline(s, 6.667, 1.85, 6.55)
for i, ref in enumerate(refs):
    c, k = divmod(i, 5)
    x, y = colx[c], 1.85 + k * 0.92
    mono(s, x, y + 0.02, 0.45, f"{i + 1:02d}", ORANGE)
    text(s, x + 0.5, y, 5.3, 0.82, ref, size=11)
    if k < 4:
        hline(s, x, x + 5.8, y + 0.86)
s._element.set("show", "0")
notes(s, "Hidden appendix slide with full references for the papers and AWS documentation cited in the deck.")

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
    if (len(visible), len(hidden)) != (10, 1):
        problems.append(f"slide count visible={len(visible)} hidden={len(hidden)}")
    for idx, sl in enumerate(deck.slides, 1):
        xml = etree.tostring(sl._element).decode()
        for v in set(__import__("re").findall(r'srgbClr val="([0-9A-Fa-f]{6})"', xml)):
            if v.upper() not in PALETTE:
                problems.append(f"slide {idx}: colour {v} not in palette")
        if "schemeClr" in xml:
            problems.append(f"slide {idx}: theme colour reference left in a shape")
        for sz in __import__("re").findall(r'\bsz="(\d+)"', xml):
            if int(sz) < 1000:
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
