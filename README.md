# shortsmith

Topic in, finished vertical short out (1080x1920 MP4): script, voice, visuals, word-highlighted captions.

```bash
pip install -r requirements.txt
python3 make.py "AI hallucinations"
```

Needs macOS (uses the built-in `say` voice and system fonts).

- **Script:** `scripts/<topic>.txt` if it exists (hand-editable), otherwise built from the Wikipedia summary of the topic.
- **Voice:** macOS text-to-speech.
- **Visuals:** drawn by the program with Pillow. No stock or third-party images.
- **Output:** `output/<topic>.mp4`, plus a `.txt` with the post title and description.
