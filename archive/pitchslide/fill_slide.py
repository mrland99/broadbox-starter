"""Fill the E. Colinators pitch slide: overnight BroadBox results (left) and the Day-2 nozzle-camera work (right).
Keeps the slide's existing GIF, photo and divider line where they are."""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SRC, OUT = "src.pptx", "e colinators (filled).pptx"
AGENT_GIF = "/Users/trehman/broadbox/nozzle-cam/demo/trials/sonnet55_scored/agent_camera_photos.gif"
INK, MUTED = RGBColor(0x1B, 0x22, 0x1C), RGBColor(0x5B, 0x66, 0x5C)
ORANGE, BLUE, GREEN = RGBColor(0xE8, 0x5D, 0x1F), RGBColor(0x1E, 0x5A, 0xC8), RGBColor(0x2E, 0x6B, 0x3A)
FONT = "Arial"

prs = Presentation(SRC)
s = prs.slides[0]


def text(x, y, w, h, runs, size=11, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None):
    """runs: a string, or a list of paragraphs, each a list of (text, {size, color, bold}) runs."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = [[(runs, {})]] if isinstance(runs, str) else runs
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        for t, o in para:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.color.rgb = o.get("color", color)
    return tb


def stat(x, y, w, big, label, color, name):
    text(x, y, w, 0.5, big, size=26, bold=True, color=color, name=name + " number")
    text(x, y + 0.48, w, 0.55, label, size=10, color=MUTED, name=name + " label")


# ---- left: the sandbox and the overnight BroadBox runs ------------------------------------------------------------
text(0.3, 0.25, 4.55, 0.75, "Can an AI agent calibrate a 3D-printer colony picker?",
     size=18, bold=True, name="Title")
text(0.3, 1.05, 4.55, 0.75,
     [[("Our BroadBox sandbox: a Prusa printer with a steel pin picks a colony into each of two tubes, rinsing in "
        "ethanol between picks. The agent must work out where things are by experiment.", {})]],
     size=11, color=MUTED, name="Sandbox summary")
text(0.3, 4.0, 4.55, 0.3, "Overnight on BroadBox: 13 agent setups, 2 sandbox versions",
     size=11, bold=True, name="Overnight heading")
stat(0.3, 4.3, 1.45, "25 / 25", "runs handed in a protocol that finished", GREEN, "Overnight finished")
stat(1.85, 4.3, 1.45, "967 mm", "shortest travel (our v1 reference: 1,475)", ORANGE, "Overnight best")
stat(3.4, 4.3, 1.45, "4", "AI model families (Claude, GPT, Gemini, DeepSeek)", BLUE, "Overnight models")

# ---- right: Day 2, the camera beside the nozzle ------------------------------------------------------------------
pic = s.shapes.add_picture(AGENT_GIF, Inches(8.05), Inches(0.44), height=Inches(1.3))
pic.name = "What the agent saw (animated)"
pic._element.nvPicPr.cNvPr.set("descr", "Every photo Claude Sonnet 5.5 took with the camera beside the nozzle in its scored run")
text(8.05, 1.78, 1.6, 0.3, "What the AI agent saw", size=9, color=MUTED, name="Agent GIF caption")
text(5.25, 1.78, 2.7, 0.3, "The real rig", size=9, color=MUTED, name="Rig caption")

text(5.25, 2.15, 4.45, 0.4, "Day 2: the only camera rides on the nozzle", size=15, bold=True,
     name="Day 2 heading")
text(5.25, 2.55, 4.45, 0.85,
     "No fixed camera: the agent moves the nozzle to look, each photo costs credits, and its protocol must still "
     "work on 16 hidden copies of the deck with real-rig errors.", size=11, color=MUTED, name="Day 2 summary")
stat(5.25, 3.45, 1.45, "6 / 6", "Claude Sonnet 5.5 runs: working, robust protocol", GREEN, "Day 2 agent")
stat(6.8, 3.45, 1.45, "0 / 20", "decks solved by shortcuts that skip calibration", ORANGE, "Day 2 shortcuts")
stat(8.35, 3.45, 1.4, "0 / 30", "faulty steps passed by our vision Step Verifier", BLUE, "Day 2 verifier")
text(5.25, 4.65, 4.45, 0.45,
     "Also built: an interactive showcase page, a live dashboard with voice and Slack alerts, and a bridge that "
     "drives the real Prusa and camera.", size=10, color=INK, name="Also built")
text(5.25, 5.15, 4.45, 0.25, "github.com/mrland99/broadbox-starter  (branch talha/nozzle-camera)", size=9,
     color=MUTED, name="Repo link")

s.notes_slide.notes_text_frame.text = (
    "Overnight (BroadBox, version 1 of our sandbox): 13 agent configurations each played image_only and heights_given "
    "once; all 25 scored runs handed in a protocol that finished and beat random answers. Best travel 967 mm "
    "(Gemini 4 Neon, max effort, image_only); median about 980 mm. Our version-1 reference route was 1,475 mm, so "
    "agents found shorter routes; version 2 now plans the reference with the route planner. Low effort hurt Claude "
    "most (Sonnet 5.5 low: 1,362 mm on image_only).\n"
    "Day 2 (our own trials, rough look): nozzle_camera version; Claude Sonnet 5.5 handed in working protocols in 6 of 6 runs "
    "(1,270 mm, robust on 16 of 16 hidden copies; 1,090 mm, 14 of 16), 7 experiments each. Shortcuts fail on 20 of "
    "20 decks; the Step Verifier's vision judge passed 0 of 30 faulty steps.")
prs.save(OUT)
print("wrote", OUT)
