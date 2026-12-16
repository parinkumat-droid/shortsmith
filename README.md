# shortsmith

**Live:** [first Short](https://youtube.com/shorts/pM9Jx0y69LA) · [channel](https://www.youtube.com/channel/UCzkT6-L-0TEG0Y5YdxQ-RaA)

The engine behind **One AI Idea**: one AI concept per short, in plain words, for people who use chatbots and want to know how they behave.

Topic in, finished vertical short out (1080x1920 MP4): script, voice, visuals, word-highlighted captions.

```bash
pip install -r requirements.txt
python3 make.py "AI hallucinations"
```

## Automatic daily videos

`.github/workflows/daily.yml` runs `python3 auto.py` every day at 9:00 AM IST (GitHub may start it late). It takes the next topic in `topics.txt`, renders it and commits the MP4 to `output/`. Run it any time from the Actions tab. Posting to YouTube is manual.

Scripts built from Wikipedia are not reviewed, so watch each video before posting.

## Requirements

Needs macOS (uses the built-in `say` voice and system fonts).

- **Script:** `scripts/<topic>.txt` if it exists (hand-editable), otherwise built from the Wikipedia summary of the topic.
- **Voice:** macOS text-to-speech.
- **Music:** a chord loop synthesised by the program, mixed under the voice.
- **No API keys or secrets needed.**
- **Visuals:** drawn by the program with Pillow. No stock or third-party images.
- **Output:** `output/<topic>.mp4`, plus a `.txt` with the post title and description.
