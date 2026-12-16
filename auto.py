#!/usr/bin/env python3
"""Make a video for the next topic in topics.txt that does not have one yet."""
import sys

from make import ROOT, render, slug

for topic in (ROOT / "topics.txt").read_text().splitlines():
    if topic.strip() and not (ROOT / "output" / (slug(topic) + ".mp4")).exists():
        render(topic.strip(), "Samantha")
        sys.exit()
print("Every topic already has a video. Add more to topics.txt.")
