# Overwatch DSA Overlay Quizzer

A transparent, always-on-top flashcard overlay that quizzes you on Data Structures & Algorithms while you play Overwatch (or any other game). Summon a card on death, in queue, between rounds — pick an answer with a hotkey, get instant feedback, and let a lightweight SM-2 spaced-repetition scheduler bring it back at the right time.

---

## Keybinds

All hotkeys are global — they fire even while Overwatch has focus. Number keys are deliberately **not** used directly so they don't fight with your ability binds; everything is `Alt`-modified.

| Action            | Default Key        | What it does                                 |
|-------------------|--------------------|----------------------------------------------|
| **Summon card**   | `Alt + Q`          | Pop up the next card that's due              |
| **Answer 1**      | `Alt + 1`          | Pick the first option                        |
| **Answer 2**      | `Alt + 2`          | Pick the second option                       |
| **Answer 3**      | `Alt + 3`          | Pick the third option                        |
| **Answer 4**      | `Alt + 4`          | Pick the fourth option                       |
| **Skip card**     | `Alt + S`          | Hide the card without grading it             |
| **Dismiss**       | `Alt + W`          | Close the overlay                            |
| **Open settings** | `Ctrl + Alt + S`   | Open the in-app settings panel (rebind keys, drag the window) |

### Don't like the defaults? Rebind in-app

Press **`Ctrl + Alt + S`** any time to open the settings panel. From there:

- Click **Rebind** next to any action, then press the new combo you want. Esc cancels.
- **Drag the panel** with your mouse to move the overlay anywhere on screen.
- Click **Done** when you're finished.

Your changes are saved instantly to `data/settings.json` and persist across restarts. Want to start over? Delete that file.

You can also still edit `config.py` to change the *defaults* — settings.json overrides take precedence.

---

## Installation

You'll need **Python 3.10+**.

```bash
git clone https://github.com/<your-user>/ow-dsa-overlay.git
cd ow-dsa-overlay

python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell: .venv\Scripts\Activate.ps1)
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

---

## Running it

```bash
python main.py
```

You should see:

```
OW DSA Overlay running. Press alt+q to summon a card.
```

Leave that terminal open — closing it kills the overlay. Press `Ctrl+C` in the terminal to quit cleanly.

### Overwatch setup (important!)

Set Overwatch to **Borderless Windowed** in *Video → Display Mode*. Exclusive fullscreen on Windows blocks third-party overlays from drawing on top of the game.

### Platform notes

- **Windows** — works out of the box.
- **Linux** — the `keyboard` library needs root: run with `sudo python main.py`.
- **macOS** — grant Accessibility permission to your terminal in *System Settings → Privacy & Security → Accessibility*.

---

## How to use it

1. Launch Overwatch and the overlay (`python main.py`).
2. Queue up. When you have a spare moment — sitting in queue, dead in respawn, between rounds — press `Alt + Q`.
3. A small card appears in the corner with a question and 4 options.
4. Press `Alt + 1` … `Alt + 4` to answer.
5. You'll see green for correct, red for wrong, plus a short explanation. After ~3 seconds the next due card auto-loads.
6. Press `Alt + W` whenever you want it gone.

The scheduler tracks what you got right and wrong in `data/progress.json` so cards you struggle with come back sooner.

---

## Configuration

Open `config.py` to tweak:

| Setting             | What it controls                                    |
|---------------------|-----------------------------------------------------|
| `WINDOW_WIDTH/HEIGHT` | Card size in pixels                               |
| `WINDOW_DEFAULT_POSITION` | Starting corner: `bottom-right`, `bottom-left`, `top-right`, `top-left`, `center` (overridden once you drag the window) |
| `WINDOW_MARGIN`     | Distance from the screen edge                       |
| `WINDOW_OPACITY`    | `0.0` (invisible) – `1.0` (solid)                   |
| `HOTKEYS`           | Remap any of the keybinds above                     |
| `FEEDBACK_DURATION_MS` | How long the answer feedback shows before auto-advancing |

---

## Adding your own cards

Cards live in `content/cards.json`. The schema is:

```json
{
  "id": "unique_snake_case_id",
  "topic": "hashing",
  "difficulty": 1,
  "question": "Average-case time for hash table lookup?",
  "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
  "correct": 0,
  "explanation": "Expected O(1). Worst case O(n) on collisions."
}
```

- `correct` is **0-indexed** — `0` means the first option.
- `id` must be unique (it's the key the scheduler uses to track your progress).
- `difficulty` is 1–3, currently informational.

Add as many as you want — restart `main.py` to pick them up.

---

## Resetting progress / settings

- Delete `data/progress.json` to wipe your review history.
- Delete `data/settings.json` to reset your hotkeys, window position, and opacity to the defaults from `config.py`.

---

## Troubleshooting

**Overlay isn't showing up over the game** — switch Overwatch from Fullscreen to Borderless Windowed.

**Hotkeys do nothing** — on Linux/macOS, see the platform notes above. On Windows, make sure no other app (Discord, OBS, etc.) has stolen the same hotkey.

**`ModuleNotFoundError: PyQt6`** — your venv isn't activated, or `pip install -r requirements.txt` didn't run.

**It quit when I closed the terminal** — that's expected. Run it from a terminal you'll leave open, or wrap `python main.py` in a `.bat` / shortcut.

---

## Project layout

```
ow-dsa-overlay/
├── main.py              # entry point
├── config.py            # hotkeys, window, behaviour
├── controls/hotkeys.py  # global keyboard hooks
├── overlay/             # transparent always-on-top window
├── content/
│   ├── cards.json       # the question bank
│   ├── loader.py
│   └── scheduler.py     # simplified SM-2 spaced repetition
└── data/progress.json   # your review history (auto-generated)
```

---

## Roadmap

- Auto-detect death / queue screen via template matching on the OW HUD (no hotkey needed).
- Longer-format problems for queue waits.
- Stats panel and topic filters.
