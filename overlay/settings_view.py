"""Settings panel: rebind keys (and the window is draggable in this mode).

Click "Rebind" next to an action, press the new combo, and it's saved instantly.
Press Esc to cancel a capture in progress. Click "Done" to leave settings.
"""
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence
from PyQt6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)


# Display order in the panel.
ACTION_LABELS = [
    ("summon",    "Summon card"),
    ("answer_1",  "Answer 1"),
    ("answer_2",  "Answer 2"),
    ("answer_3",  "Answer 3"),
    ("answer_4",  "Answer 4"),
    ("skip",      "Skip card"),
    ("dismiss",   "Hide overlay"),
    ("settings",  "Open settings"),
]


SETTINGS_QSS = """
QFrame#settings {
    background-color: rgba(18, 18, 22, 240);
    border: 1px solid rgba(255, 255, 255, 40);
    border-radius: 14px;
}
QLabel { color: #e8e8ec; }
QLabel#title  { color: #ff9b3d; font-size: 12px; font-weight: bold; letter-spacing: 2px; }
QLabel.action { font-size: 12px; }
QLabel.combo  { font-size: 12px; color: #8aa9ff; font-weight: bold; min-width: 110px; }
QLabel.combo[capturing="true"] { color: #ffcf6b; }
QLabel#hint   { color: #888892; font-size: 10px; }
QPushButton {
    background: #2b2b32; color: #e8e8ec;
    border: 1px solid #44444c; border-radius: 6px;
    padding: 3px 10px; font-size: 11px;
}
QPushButton:hover { background: #3a3a42; }
QPushButton#done {
    background: #ff9b3d; color: #1a1a1a; font-weight: bold;
    padding: 4px 14px;
}
QPushButton#done:hover { background: #ffb265; }
"""


class SettingsView(QFrame):
    def __init__(self, settings, on_rebind, on_done):
        super().__init__()
        self.setObjectName("settings")
        self.setStyleSheet(SETTINGS_QSS)
        self.settings = settings
        self.on_rebind = on_rebind
        self.on_done = on_done

        self._capturing_action = None       # str | None
        self._row_widgets = {}              # action -> (combo_label, rebind_btn)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 14, 20, 12)
        outer.setSpacing(6)

        title = QLabel("SETTINGS  ·  DRAG WINDOW TO MOVE")
        title.setObjectName("title")
        outer.addWidget(title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(3)
        for row, (action, label) in enumerate(ACTION_LABELS):
            name = QLabel(label)
            name.setProperty("class", "action")

            combo_label = QLabel("")
            combo_label.setProperty("class", "combo")

            btn = QPushButton("Rebind")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.clicked.connect(lambda _checked=False, a=action: self._begin_capture(a))

            grid.addWidget(name, row, 0)
            grid.addWidget(combo_label, row, 1)
            grid.addWidget(btn, row, 2)
            self._row_widgets[action] = (combo_label, btn)
        outer.addLayout(grid)

        outer.addStretch()

        bottom = QHBoxLayout()
        hint = QLabel("Esc cancels  ·  click Rebind, then press your combo")
        hint.setObjectName("hint")
        bottom.addWidget(hint)
        bottom.addStretch()

        done_btn = QPushButton("Done")
        done_btn.setObjectName("done")
        done_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        done_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        done_btn.clicked.connect(lambda: self.on_done())
        bottom.addWidget(done_btn)
        outer.addLayout(bottom)

        # The view itself receives key presses while capturing.
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    # Called by OverlayWindow when entering edit mode.
    def refresh_bindings(self):
        self._capturing_action = None
        all_hk = self.settings.get_all_hotkeys()
        for action, (combo_label, btn) in self._row_widgets.items():
            combo_label.setText(_pretty(all_hk.get(action, "")))
            self._set_capturing_style(combo_label, False)
            btn.setText("Rebind")

    # ----- capture flow -----
    def _begin_capture(self, action: str):
        # Clicking the same Rebind again cancels.
        if self._capturing_action == action:
            self._cancel_capture()
            return
        self._cancel_capture()
        self._capturing_action = action
        combo_label, btn = self._row_widgets[action]
        combo_label.setText("press combo…")
        self._set_capturing_style(combo_label, True)
        btn.setText("Cancel")
        self.setFocus()

    def _cancel_capture(self):
        if self._capturing_action is None:
            return
        action = self._capturing_action
        self._capturing_action = None
        combo_label, btn = self._row_widgets[action]
        combo_label.setText(_pretty(self.settings.get_hotkey(action)))
        self._set_capturing_style(combo_label, False)
        btn.setText("Rebind")

    def _commit_capture(self, combo: str):
        action = self._capturing_action
        self._capturing_action = None
        self.on_rebind(action, combo)
        combo_label, btn = self._row_widgets[action]
        combo_label.setText(_pretty(combo))
        self._set_capturing_style(combo_label, False)
        btn.setText("Rebind")

    @staticmethod
    def _set_capturing_style(label: QLabel, capturing: bool):
        label.setProperty("capturing", "true" if capturing else "false")
        # Re-apply stylesheet so the dynamic property takes effect.
        label.style().unpolish(label)
        label.style().polish(label)

    # ----- key capture -----
    def keyPressEvent(self, event):
        if self._capturing_action is None:
            super().keyPressEvent(event)
            return

        key = event.key()
        if key == Qt.Key.Key_Escape:
            self._cancel_capture()
            event.accept()
            return

        # Wait until a non-modifier key is pressed.
        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt,
                   Qt.Key.Key_Meta, Qt.Key.Key_AltGr):
            event.accept()
            return

        combo = _qt_to_combo(event.modifiers(), key)
        if not combo:
            event.accept()
            return

        self._commit_capture(combo)
        event.accept()


def _qt_to_combo(modifiers, key) -> str:
    """Convert a Qt key event into a `keyboard`-library combo string like 'ctrl+alt+q'."""
    parts = []
    if modifiers & Qt.KeyboardModifier.ControlModifier:
        parts.append("ctrl")
    if modifiers & Qt.KeyboardModifier.AltModifier:
        parts.append("alt")
    if modifiers & Qt.KeyboardModifier.ShiftModifier:
        parts.append("shift")
    if modifiers & Qt.KeyboardModifier.MetaModifier:
        parts.append("windows")

    seq = QKeySequence(key).toString()
    if not seq:
        return ""
    parts.append(seq.lower())
    return "+".join(parts)


def _pretty(combo: str) -> str:
    if not combo:
        return "(unbound)"
    return "+".join(p.capitalize() for p in combo.split("+"))
