"""Central configuration. Edit hotkeys, position, and opacity here."""
from pathlib import Path

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

CARDS_PATH = ROOT / "content" / "cards.json"
PROGRESS_PATH = DATA_DIR / "progress.json"

# --- Window ---
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 300
WINDOW_MARGIN = 24                # px from screen edge
WINDOW_POSITION = "bottom-right"  # bottom-right | bottom-left | top-right | top-left | center
WINDOW_OPACITY = 0.92

# --- Hotkeys (uses `keyboard` library syntax) ---
# Number keys are reserved for OW abilities — we use Alt+number to avoid conflict.
HOTKEYS = {
    "summon":   "alt+q",   # Show next due card
    "dismiss":  "alt+w",   # Hide overlay
    "skip":     "alt+s",   # Skip without grading
    "answer_1": "alt+1",
    "answer_2": "alt+2",
    "answer_3": "alt+3",
    "answer_4": "alt+4",
}

# --- Behaviour ---
FEEDBACK_DURATION_MS = 2800       # ms of feedback before auto-advancing to next card
