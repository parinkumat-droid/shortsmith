#!/usr/bin/env python3
"""Topic in, vertical short out: script, voice, visuals, captions.

    python3 make.py "Large language model"
"""
import argparse, json, os, random, re, ssl, subprocess, sys, tempfile, urllib.parse, urllib.request, wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
W, H, FPS = 1080, 1920, 30
FONTS = "/System/Library/Fonts/Supplemental/"
PALETTES = [("#10131f", "#d7ff3f"), ("#1b1035", "#ff7ac6"), ("#06232a", "#4ff5d2"),
            ("#2a1206", "#ffb545"), ("#0b1a3a", "#6fc3ff")]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def write_script(topic):
    """Use scripts/<topic>.txt if present, else build one from Wikipedia."""
    path = ROOT / "scripts" / (slug(topic) + ".txt")
    if path.exists():
        return [l.strip() for l in path.read_text().splitlines() if l.strip()], None
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(topic.replace(" ", "_"))
    req = urllib.request.Request(url, headers={"User-Agent": "shortsmith/1.0"})
    # python.org builds on macOS ship without CA certificates; use the system bundle.
    ca = "/etc/ssl/cert.pem"
    context = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)
    with urllib.request.urlopen(req, timeout=20, context=context) as r:
        data = json.load(r)
    if data.get("type") != "standard":
        sys.exit("No clear article for %r. Use a more exact topic or add %s" % (topic, path))
    text = re.sub(r"\s*\([^()]*\)", "", data["extract"])
    lines, words = ["What is %s? Here it is in under a minute." % topic], 0
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text):
        words += len(s.split())
        if words > 100 and len(lines) > 1:
            break
        lines.append(s)
    lines.append("Follow for one AI idea at a time.")
    source = "Text adapted from Wikipedia (CC BY-SA 4.0): " + data["content_urls"]["desktop"]["page"]
    path.write_text("\n".join(lines) + "\n")
    path.with_suffix(".source").write_text(source + "\n")
    return lines, source


def speak(line, voice, path):
    subprocess.run(["say", "-v", voice, "-r", "185", "-o", str(path),
                    "--data-format=LEI16@44100", "--", line], check=True)
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def font(size, name="Arial Bold.ttf"):
    return ImageFont.truetype(FONTS + name, size)


def wrap(draw, words, f, width):
    rows = [[]]
    for w in words:
        if rows[-1] and draw.textlength(" ".join(rows[-1] + [w]), font=f) > width:
            rows.append([])
        rows[-1].append(w)
    return rows


def background(i, total, topic):
    """Original art: a small network diagram that differs for every scene."""
    bg, accent = PALETTES[i % len(PALETTES)]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    rng = random.Random(slug(topic) + str(i))
    layers = [rng.randint(2, 5) for _ in range(4)]
    nodes = [[(150 + x * 260, 760 + int((y - (n - 1) / 2) * 150)) for y in range(n)]
             for x, n in enumerate(layers)]
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                d.line([p, q], fill=accent if rng.random() < .2 else "#4a4f63", width=4)
    for layer in nodes:
        for x, y in layer:
            d.ellipse([x - 36, y - 36, x + 36, y + 36],
                      fill=accent if rng.random() < .45 else bg, outline=accent, width=6)
    title = font(92, "Impact.ttf")
    for r, row in enumerate(wrap(d, topic.upper().split(), title, 940)):
        d.text((W / 2, 180 + r * 110), " ".join(row), font=title, fill=accent, anchor="mm")
    for s in range(total):
        x = 70 + s * (940 / total)
        d.rounded_rectangle([x, 70, x + 940 / total - 10, 84], 7, fill=accent if s <= i else "#4a4f63")
    return img, accent


def caption(base, accent, words, active):
    img = base.copy()
    d = ImageDraw.Draw(img)
    f = font(82, "Arial Black.ttf")
    rows = wrap(d, words, f, 900)
    n = 0
    for r, row in enumerate(rows):
        x = (W - d.textlength(" ".join(row), font=f)) / 2
        for w in row:
            d.text((x, 1220 + r * 115), w, font=f, fill=accent if n == active else "white",
                   stroke_width=6, stroke_fill="black")
            x += d.textlength(w + " ", font=f)
            n += 1
    return img


def render(topic, voice):
    lines, source = write_script(topic)
    out = ROOT / "output" / (slug(topic) + ".mp4")
    out.parent.mkdir(exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        frames, audio, count = [], wave.open(str(tmp / "voice.wav"), "wb"), 0
        audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(44100)
        for i, line in enumerate(lines):
            seconds = speak(line, voice, tmp / "line.wav")
            with wave.open(str(tmp / "line.wav")) as w:
                audio.writeframes(w.readframes(w.getnframes()))
            base, accent = background(i, len(lines), topic)
            words = line.split()
            weights = [len(w) + 2 + (5 if w[-1] in ",.?!:" else 0) for w in words]
            done = 0
            for j in range(len(words)):
                start = j - j % 4
                png = tmp / ("f%04d.png" % count)
                caption(base, accent, words[start:start + 4], j - start).save(png)
                dur = seconds * weights[j] / sum(weights)
                frames.append("file '%s'\nduration %.4f\n" % (png.name, dur))
                done, count = done + dur, count + 1
        audio.close()
        frames.append("file 'f%04d.png'\n" % (count - 1))
        (tmp / "list.txt").write_text("".join(frames))
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", str(tmp / "list.txt"), "-i", str(tmp / "voice.wav"),
                        "-vf", "fps=%d,format=yuv420p" % FPS, "-c:v", "libx264", "-crf", "22",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                        str(out)], check=True)
    side = ROOT / "scripts" / (slug(topic) + ".source")
    credit = source or (side.read_text().strip() if side.exists() else "")
    out.with_suffix(".txt").write_text(
        "%s, explained #Shorts\n\n%s\n\nVoice is computer generated.\n%s\n" % (topic, " ".join(lines), credit))
    print("Wrote", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("topic")
    p.add_argument("--voice", default="Samantha")
    a = p.parse_args()
    render(a.topic, a.voice)
