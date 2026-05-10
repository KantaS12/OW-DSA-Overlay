"""Entry point. Wires together the overlay window, scheduler, and global hotkeys."""
import sys
import signal

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

import config
from settings import Settings
from overlay.window import OverlayWindow
from controls.hotkeys import HotkeyManager
from content.loader import CardLibrary
from content.scheduler import Scheduler


def main():
    app = QApplication(sys.argv)
    # Don't quit when the (hidden) overlay is closed — we sit in the tray-less background.
    app.setQuitOnLastWindowClosed(False)

    settings = Settings(
        config.SETTINGS_PATH,
        defaults={"hotkeys": config.HOTKEYS, "opacity": config.WINDOW_OPACITY},
    )

    library = CardLibrary(config.CARDS_PATH)
    scheduler = Scheduler(library, config.PROGRESS_PATH)

    hotkeys = HotkeyManager(settings)
    overlay = OverlayWindow(scheduler, settings, hotkeys, config)
    hotkeys.bind(overlay)
    hotkeys.reload()

    # Let Ctrl+C in the launching terminal kill the app cleanly.
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    keep_alive = QTimer()
    keep_alive.start(500)
    keep_alive.timeout.connect(lambda: None)

    summon = settings.get_hotkey("summon")
    settings_combo = settings.get_hotkey("settings")
    print(f"OW DSA Overlay running.")
    print(f"  Press {summon} to summon a card.")
    print(f"  Press {settings_combo} to open settings (rebind keys, drag to move).")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
