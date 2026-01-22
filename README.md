# HandGesture — Hand-Gesture Controlled Endless Runner

Simple endless-runner game controlled by real-time hand gestures detected with MediaPipe.

Features
- Two-lane endless runner with jump and roll gestures
- Left-hand double-pinch activates temporary power (invincibility)
- Smooth player animations and basic obstacle types

Requirements
- Python 3.9+
- OpenCV
- MediaPipe 0.10.9 (important: this project uses the older `solutions` API)
- Pygame

Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run

```bash
python main.py
```

Controls
- Right hand: move left/right/up/down to control the player
- Left hand: double-pinch to activate power
- Press `q` in the webcam window to quit
- Press `r` in the game window to restart after game over

Notes
- MediaPipe version must be pinned to `0.10.9` to match the code's use of `mp.solutions`.
- If you want keyboard fallback for testing, open an issue or request and I'll add it.

License
- MIT (see LICENSE)
