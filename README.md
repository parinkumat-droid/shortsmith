# shortsmith

**Live:** [first Short](https://youtube.com/shorts/pM9Jx0y69LA) · [channel](https://www.youtube.com/channel/UCzkT6-L-0TEG0Y5YdxQ-RaA)

The engine behind **One AI Idea**: one AI concept per short, in plain words, for people who use chatbots and want to know how they behave.

Topic in, finished vertical short out (1080x1920 MP4): script, voice, visuals, word-highlighted captions.

```bash
pip install -r requirements.txt
python3 make.py "AI hallucinations"
```

Needs macOS (uses the built-in `say` voice and system fonts).

- **Script:** `scripts/<topic>.txt` if it exists (hand-editable), otherwise built from the Wikipedia summary of the topic.
- **Voice:** macOS text-to-speech.
- **Music:** a chord loop synthesised by the program, mixed under the voice.
- **No API keys or secrets needed.**
- **Visuals:** drawn by the program with Pillow. No stock or third-party images.
- **Output:** `output/<topic>.mp4`, plus a `.txt` with the post title and description.
