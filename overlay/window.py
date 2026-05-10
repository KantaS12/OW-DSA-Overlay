"""Transparent always-on-top overlay window.

Two display modes hosted in a QStackedLayout:
- card view (default, click-through, hotkey-driven)
- settings view (edit mode: interactive, draggable, hotkey rebind)
"""
import random

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QStackedLayout, QWidget

from .card_view import CardView
from .settings_view import SettingsView


class OverlayWindow(QWidget):
    def __init__(self, scheduler, settings, hotkey_manager, config):
        super().__init__()
        self.scheduler = scheduler
        self.settings = settings
        self.hotkey_manager = hotkey_manager
        self.config = config

        self.current_card = None
        self.answered = False
        self.edit_mode = False
        self._drag_offset = None

        # ----- window flags -----
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        # Click-through by default — game gets the mouse. Disabled in edit mode.
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        self.setWindowOpacity(self.settings.get_opacity())
        self.resize(self.config.WINDOW_WIDTH, self.config.WINDOW_HEIGHT)
        self._restore_position()

        # ----- views -----
        self.card_view = CardView(settings)
        self.settings_view = SettingsView(
            settings,
            on_rebind=self._on_rebind,
            on_done=self._exit_edit_mode,
        )

        self._stack = QStackedLayout(self)
        self._stack.setContentsMargins(0, 0, 0, 0)
        self._stack.addWidget(self.card_view)
        self._stack.addWidget(self.settings_view)
        self._stack.setCurrentWidget(self.card_view)

        self._feedback_timer = QTimer(self)
        self._feedback_timer.setSingleShot(True)
        self._feedback_timer.timeout.connect(self.show_next_card)

    # ----- positioning -----
    def _restore_position(self):
        saved = self.settings.get_window_position()
        if saved and isinstance(saved, list) and len(saved) == 2:
            self.move(int(saved[0]), int(saved[1]))
        else:
            self._position_default()

    def _position_default(self):
        screen = QApplication.primaryScreen().geometry()
        m = self.config.WINDOW_MARGIN
        w, h = self.width(), self.height()
        pos = self.config.WINDOW_DEFAULT_POSITION
        if pos == "bottom-right":
            self.move(screen.width() - w - m, screen.height() - h - m)
        elif pos == "bottom-left":
            self.move(m, screen.height() - h - m)
        elif pos == "top-right":
            self.move(screen.width() - w - m, m)
        elif pos == "top-left":
            self.move(m, m)
        else:
            self.move((screen.width() - w) // 2, (screen.height() - h) // 2)

    # ----- hotkey slots (all guard against edit mode) -----
    def show_next_card(self):
        if self.edit_mode:
            return
        self._feedback_timer.stop()
        card = self.scheduler.next_card()
        self.answered = False
        if card is None:
            self.current_card = None
            self.card_view.show_message("No cards due. ✨")
        else:
            self.current_card = self._shuffle_options(card)
            self.card_view.show_card(self.current_card)
        self.show()

    def handle_answer(self, index: int):
        if self.edit_mode or self.current_card is None or self.answered:
            return
        if not (0 <= index < len(self.current_card["options"])):
            return
        correct = index == self.current_card["correct"]
        self.scheduler.grade(self.current_card["id"], correct)
        self.card_view.show_feedback(self.current_card, index, correct)
        self.answered = True
        self._feedback_timer.start(self.config.FEEDBACK_DURATION_MS)

    def skip_card(self):
        if self.edit_mode:
            return
        self._feedback_timer.stop()
        self.show_next_card()

    def dismiss(self):
        if self.edit_mode:
            return
        self._feedback_timer.stop()
        self.hide()

    # ----- edit mode -----
    def toggle_edit_mode(self):
        if self.edit_mode:
            self._exit_edit_mode()
        else:
            self._enter_edit_mode()

    def _enter_edit_mode(self):
        self.edit_mode = True
        self._feedback_timer.stop()
        # Suspend ALL global hotkeys while editing — otherwise pressing the
        # combo you're trying to set would re-fire the existing binding.
        self.hotkey_manager.unregister_all()
        # Make the window interactive.
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.settings_view.refresh_bindings()
        self._stack.setCurrentWidget(self.settings_view)
        self.show()
        self.raise_()
        self.activateWindow()
        self.settings_view.setFocus()

    def _exit_edit_mode(self):
        if not self.edit_mode:
            return
        self.edit_mode = False
        # Save position before going back to passive state.
        pos = self.pos()
        self.settings.set_window_position(pos.x(), pos.y())
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.card_view.refresh_hint()
        self._stack.setCurrentWidget(self.card_view)
        # Re-register hotkeys with whatever bindings settings now has.
        self.hotkey_manager.reload()
        self.hide()

    def _on_rebind(self, action: str, combo: str):
        self.settings.set_hotkey(action, combo)
        # Hotkeys are unregistered for the duration of edit mode; they'll be
        # rebuilt from settings on _exit_edit_mode().

    # ----- drag (only meaningful in edit mode) -----
    def mousePressEvent(self, event):
        if self.edit_mode and event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.edit_mode and self._drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.edit_mode and self._drag_offset is not None:
            self._drag_offset = None
            pos = self.pos()
            self.settings.set_window_position(pos.x(), pos.y())
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    # ----- helpers -----
    @staticmethod
    def _shuffle_options(card: dict) -> dict:
        """Return a copy of `card` with options randomly reordered and `correct`
        remapped. Card id is unchanged so scheduler progress is preserved."""
        order = list(range(len(card["options"])))
        random.shuffle(order)
        return {
            **card,
            "options": [card["options"][i] for i in order],
            "correct": order.index(card["correct"]),
        }