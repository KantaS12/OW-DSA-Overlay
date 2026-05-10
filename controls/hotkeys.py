"""Global hotkeys.

The `keyboard` library hooks at the OS level so it works while the game has focus.
Its callbacks fire on a non-GUI thread, so we bounce events into the Qt event loop
via signals before touching the overlay.

The manager reads its bindings from the Settings object on every reload(), so
rebinding through the in-app settings panel just calls reload() and the new
combos take effect immediately.
"""
import keyboard
from PyQt6.QtCore import QObject, pyqtSignal


class HotkeyManager(QObject):
    summon_signal = pyqtSignal()
    dismiss_signal = pyqtSignal()
    skip_signal = pyqtSignal()
    answer_signal = pyqtSignal(int)  # 0-indexed
    settings_signal = pyqtSignal()

    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self._handles = []

    def bind(self, overlay):
        """Connect signals to the overlay's slots. Call once, after the overlay
        exists. Qt makes the cross-thread connection safe."""
        self.summon_signal.connect(overlay.show_next_card)
        self.dismiss_signal.connect(overlay.dismiss)
        self.skip_signal.connect(overlay.skip_card)
        self.answer_signal.connect(overlay.handle_answer)
        self.settings_signal.connect(overlay.toggle_edit_mode)

    def reload(self):
        """Tear down any existing hotkeys and re-register from current settings."""
        self.unregister_all()
        hk = self.settings.get_all_hotkeys()
        self._safe_add(hk.get("summon"),   lambda: self.summon_signal.emit())
        self._safe_add(hk.get("dismiss"),  lambda: self.dismiss_signal.emit())
        self._safe_add(hk.get("skip"),     lambda: self.skip_signal.emit())
        self._safe_add(hk.get("settings"), lambda: self.settings_signal.emit())
        for i in range(4):
            combo = hk.get(f"answer_{i + 1}")
            # default-arg trick to capture the loop variable
            self._safe_add(combo, lambda i=i: self.answer_signal.emit(i))

    def unregister_all(self):
        for h in self._handles:
            try:
                keyboard.remove_hotkey(h)
            except (KeyError, ValueError):
                pass
        self._handles = []

    # Backwards-compatible alias for the old call site.
    def start(self):
        self.reload()

    def _safe_add(self, combo, callback):
        if not combo:
            return
        try:
            handle = keyboard.add_hotkey(combo, callback)
            self._handles.append(handle)
        except (ValueError, KeyError) as e:
            print(f"[hotkeys] could not register '{combo}': {e}")
