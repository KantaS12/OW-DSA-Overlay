"""Entry point. Wires together the overlay window, scheduler, and global hotkeys."""
import sys
import signal

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

import config
from overlay.window import OverlayWindow
from controls.hotkeys import HotkeyManager
from content.loader import CardLibrary
from content.scheduler import Scheduler


def main():
    app = QApplication(sys.argv)
    # Don't quit when the (hidden) overlay is closed — we sit in the tray-less background.
    app.setQuitOnLastWindowClosed(False)

    library = CardLibrary(config.CARDS_PATH)
    scheduler = Scheduler(library, config.PROGRESS_PATH)
    overlay = OverlayWindow(scheduler, config)

    hotkeys = HotkeyManager(overlay, config.HOTKEYS)
    hotkeys.start()

    # Let Ctrl+C in the launching terminal kill the app cleanly.
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    keep_alive = QTimer()
    keep_alive.start(500)
    keep_alive.timeout.connect(lambda: None)

    print(f"OW DSA Overlay running. Press {config.HOTKEYS['summon']} to summon a card.")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
