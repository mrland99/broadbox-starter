"""Step Verifier: did a protocol step really happen, judged from the robot's own nozzle-camera frame?

Two judges look at the same frame:

* `rule_verdict` reads the picture directly. It finds the pin tip (or, when the tip has gone out of sight inside a
  container, the end of the visible pin), and looks at the colours right around it: colony, bare agar, a tube
  opening, the ethanol box opening, or anything else. It needs no network and runs in milliseconds.
* `model_verdict` asks a Claude vision model the same question and returns the same verdict format. It needs an
  Anthropic API key with usage left; when the call cannot be made it says so instead of guessing.

A verdict is a dict: {"step", "verdict": "green" | "amber" | "red", "reason", "confidence", "judge"}.
Green means the frame shows the step done; amber means it cannot tell (for example the tip hovers over the right
opening but may not reach the liquid); red means the frame shows the step not done.

  python mission-control/verify.py FRAME.png pick|dip|rinse [--model claude-opus-5-5]
"""
import base64
import io
import json
import sys

import numpy as np
from PIL import Image

# The simulation's flat colours (stated to the agent in the sandbox's instructions).
CLASSES = {"colony": (230, 110, 80), "agar": (245, 225, 150), "dish wall": (200, 170, 90),
           "tube opening": (150, 200, 255), "tube wall": (30, 90, 200), "ethanol": (120, 220, 210),
           "ethanol box wall": (0, 120, 110), "rack": (150, 150, 150), "print sheet": (62, 72, 62),
           "grid line": (205, 210, 195), "off the sheet": (90, 90, 90)}
PIN, TIP = (60, 60, 60), (220, 0, 0)
STEPS = {"pick": "the pin tip goes into a colony on the agar",
         "dip": "the pin tip goes down into the liquid of a culture tube",
         "rinse": "the pin tip goes down into the ethanol in the ethanol box"}


def _mask(a, rgb, tol=6):
    return np.all(np.abs(a.astype(int) - np.array(rgb)) <= tol, axis=2)


def _around(a, cy, cx, r0, r1):
    """Counts of each colour class in a ring of radius r0..r1 pixels around (cx, cy)."""
    h, w, _ = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(yy - cy, xx - cx)
    ring = (d >= r0) & (d <= r1)
    return {name: int((_mask(a, rgb) & ring).sum()) for name, rgb in CLASSES.items()}


def rule_verdict(png_bytes, step):
    """Judge one frame by the colours under and around the pin tip."""
    a = np.asarray(Image.open(io.BytesIO(png_bytes)).convert("RGB"))
    h, w, _ = a.shape
    tip = np.argwhere(_mask(a, TIP))
    pin = np.argwhere(_mask(a, PIN))
    out = {"step": step, "judge": "rule"}
    if len(tip):
        cy, cx = tip.mean(axis=0)
        rad = max(3.0, np.sqrt(len(tip) / np.pi))
        counts = _around(a, cy, cx, rad + 1, rad + 7)
        hidden = False
    elif len(pin):
        # The tip is out of sight inside a container: the pin's lower end is the end nearest the image centre.
        d = np.hypot(pin[:, 0] - h / 2, pin[:, 1] - w / 2)
        cy, cx = pin[int(np.argmin(d))]
        counts = _around(a, cy, cx, 2, 9)
        hidden = True
    else:
        return {**out, "verdict": "amber", "reason": "The pin is not in this frame, so the step cannot be judged.",
                "confidence": 0.3}
    seen = max(counts, key=counts.get) if any(counts.values()) else "nothing"
    near_colony = counts["colony"] > 0
    if step == "pick":
        if near_colony:
            return {**out, "verdict": "green", "reason": "The pin tip is on a colony.", "confidence": 0.9}
        return {**out, "verdict": "red", "reason": f"The pin tip is on {seen}, not on a colony.", "confidence": 0.85}
    if step == "dip":
        if seen in ("tube opening", "tube wall") and hidden:
            return {**out, "verdict": "green", "reason": "The pin goes down inside a tube opening.", "confidence": 0.8}
        if seen in ("tube opening", "tube wall"):
            return {**out, "verdict": "amber", "reason": "The pin tip is over a tube opening but still visible, so it "
                    "may not reach the liquid.", "confidence": 0.6}
        return {**out, "verdict": "red", "reason": f"The pin is over {seen}, not in a tube.", "confidence": 0.85}
    if step == "rinse":
        if seen in ("ethanol", "ethanol box wall"):
            return {**out, "verdict": "green", "reason": "The pin tip is in the ethanol box opening.", "confidence": 0.8}
        return {**out, "verdict": "red", "reason": f"The pin is over {seen}, not in the ethanol.", "confidence": 0.85}
    raise ValueError(f"unknown step {step!r}")


SYSTEM = ("You check frames from a downward-looking camera mounted beside the nozzle of a 3D-printer robot. A thin "
          "dark-grey steel pin hangs below the nozzle and ends in a red tip. The pictures are flat-coloured: colonies "
          "are orange-red dots on pale-yellow agar in a dish; culture tube openings are light-blue discs with dark-blue "
          "walls; the ethanol box opening is pale teal with a dark-teal wall; the rack is grey; the print sheet is dark "
          "green with light grid lines. When the pin goes down inside a container, its tip can disappear from view. "
          "Judge whether the frame shows the named step done. Answer green (done), amber (cannot tell, for example the "
          "tip hovers above the right opening) or red (not done), with one plain sentence of reason.")
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["verdict", "reason", "confidence"],
          "properties": {"verdict": {"type": "string", "enum": ["green", "amber", "red"]},
                         "reason": {"type": "string"}, "confidence": {"type": "number"}}}


def model_verdict(png_bytes, step, model="claude-opus-5-5", client=None):
    """Ask a Claude vision model for the same verdict. Returns None when the API cannot be used."""
    try:
        import anthropic
    except ImportError:
        return None
    client = client or anthropic.Anthropic()
    out = {"step": step, "judge": model}
    try:
        resp = client.messages.create(
            model=model, max_tokens=1024,
            system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
            output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                             "data": base64.standard_b64encode(png_bytes).decode()}},
                {"type": "text", "text": f"Step to check: {STEPS[step]}."}]}])
    except (anthropic.BadRequestError, anthropic.AuthenticationError, anthropic.PermissionDeniedError,
            anthropic.RateLimitError, anthropic.APIConnectionError, anthropic.APIStatusError,
            TypeError) as e:  # TypeError: no credentials could be found
        return {**out, "verdict": None, "reason": f"not run: {type(e).__name__}: {str(e)[:160]}", "confidence": None}
    if resp.stop_reason == "refusal":
        return {**out, "verdict": "amber", "reason": "model declined", "confidence": 0.0}
    text = next((b.text for b in resp.content if b.type == "text"), "{}")
    return {**out, **json.loads(text)}


def cli_verdict(frame_path, step, model="sonnet"):
    """The same question asked through the Claude Code command line (`claude -p`), which signs in with the user's
    own Claude login: for when no API key is available. The model opens the frame with its Read tool."""
    import subprocess
    prompt = (SYSTEM + f"\n\nOpen the image file {frame_path} with your Read tool. Step to check: {STEPS[step]}. "
              'Reply with only a JSON object: {"verdict": "green" | "amber" | "red", "reason": "<one sentence>", '
              '"confidence": <0 to 1>}.')
    out = {"step": step, "judge": f"claude-cli:{model}"}
    try:
        r = subprocess.run(["claude", "-p", prompt, "--model", model, "--strict-mcp-config", "--tools", "Read",
                            "--allowedTools", "Read"], capture_output=True, text=True, timeout=240)
        text = r.stdout.strip()
        j = json.loads(text[text.index("{"):text.rindex("}") + 1])
        if j.get("verdict") not in ("green", "amber", "red"):
            raise ValueError("no verdict")
        return {**out, **j}
    except Exception as e:  # timeouts, no JSON, CLI missing
        return {**out, "verdict": None, "reason": f"not run: {type(e).__name__}", "confidence": None}


if __name__ == "__main__":
    frame, step = sys.argv[1], sys.argv[2]
    data = open(frame, "rb").read()
    print(json.dumps(rule_verdict(data, step)))
    if "--model" in sys.argv:
        print(json.dumps(model_verdict(data, step, sys.argv[sys.argv.index("--model") + 1])))
