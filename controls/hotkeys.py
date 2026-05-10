"""Global hotkeys.

The `keyboard` library hooks at the OS level so it works while the game has focus.
Its callbacks fire on a non-GUI thread, so we bounce events into the Qt event loop
via signals before touching the overlay.
"""
import keyboard
from PyQt6.QtCore import QObject, pyqtSignal


class HotkeyManager(QObject):
    summon_signal = pyqtSignal()
    dismiss_signal = pyqtSignal()
    skip_signal = pyqtSignal()
    answer_signal = pyqtSignal(int)  # 0-indexed

    def __init__(self, overlay, hotkey_map: dict):
        super().__init__()
        self.hotkey_map = hotkey_map

        # Wire signals to the overlay's slots (Qt makes this thread-safe).
        self.summon_signal.connect(overlay.show_next_card)
        self.dismiss_signal.connect(overlay.dismiss)
        self.skip_signal.connect(overlay.skip_card)
        self.answer_signal.connect(overlay.handle_answer)

    def start(self):
        keyboard.add_hotkey(self.hotkey_map["summon"],  lambda: self.summon_signal.emit())
        keyboard.add_hotkey(self.hotkey_map["dismiss"], lambda: self.dismiss_signal.emit())
        keyboard.add_hotkey(self.hotkey_map["skip"],    lambda: self.skip_signal.emit())
        for i in range(4):
            # default-arg trick to capture the loop variable
            keyboard.add_hotkey(
                self.hotkey_map[f"answer_{i + 1}"],
                lambda i=i: self.answer_signal.emit(i),
            )
