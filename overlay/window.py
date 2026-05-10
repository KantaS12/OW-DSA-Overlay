"""Transparent always-on-top overlay window."""
import random

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget

from .card_view import CardView


class OverlayWindow(QWidget):
    """Hosts the CardView. Receives commands from HotkeyManager via Qt signals."""

    def __init__(self, scheduler, config):
        super().__init__()
        self.scheduler = scheduler
        self.config = config
        self.current_card = None
        self.answered = False

        # Frameless + always-on-top + no taskbar entry + don't accept keyboard focus.
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)  # don't steal focus from game
        self.setWindowOpacity(config.WINDOW_OPACITY)
        self.resize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        self._position_window()

        self.card_view = CardView()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.card_view)

        self._feedback_timer = QTimer(self)
        self._feedback_timer.setSingleShot(True)
        self._feedback_timer.timeout.connect(self.show_next_card)

    # ----- positioning -----
    def _position_window(self):
        screen = QApplication.primaryScreen().geometry()
        m = self.config.WINDOW_MARGIN
        w, h = self.width(), self.height()
        pos = self.config.WINDOW_POSITION
        if pos == "bottom-right":
            self.move(screen.width() - w - m, screen.height() - h - m)
        elif pos == "bottom-left":
            self.move(m, screen.height() - h - m)
        elif pos == "top-right":
            self.move(screen.width() - w - m, m)
        elif pos == "top-left":
            self.move(m, m)
        else:  # "center" or unknown
            self.move((screen.width() - w) // 2, (screen.height() - h) // 2)

    # ----- slots called by HotkeyManager -----
    def show_next_card(self):
        self._feedback_timer.stop()
        card = self.scheduler.next_card()
        self.answered = False
        if card is None:
            self.current_card = None
            self.card_view.show_message("No cards due. ✨")
        else:
            # Shuffle options each time the card appears so the correct answer
            # isn't always in the same position. The card's id is untouched, so
            # scheduler progress is preserved across shuffled views.
            self.current_card = self._shuffle_options(card)
            self.card_view.show_card(self.current_card)
        self.show()

    @staticmethod
    def _shuffle_options(card: dict) -> dict:
        """Return a copy of `card` with options randomly reordered and `correct` remapped."""
        order = list(range(len(card["options"])))
        random.shuffle(order)
        return {
            **card,
            "options": [card["options"][i] for i in order],
            "correct": order.index(card["correct"]),
        }

    def handle_answer(self, index: int):
        if self.current_card is None or self.answered:
            return
        if not (0 <= index < len(self.current_card["options"])):
            return
        correct = index == self.current_card["correct"]
        self.scheduler.grade(self.current_card["id"], correct)
        self.card_view.show_feedback(self.current_card, index, correct)
        self.answered = True
        self._feedback_timer.start(self.config.FEEDBACK_DURATION_MS)

    def skip_card(self):
        self._feedback_timer.stop()
        self.show_next_card()

    def dismiss(self):
        self._feedback_timer.stop()
        self.hide()