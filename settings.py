"""User-editable settings persisted to data/settings.json.

Defaults live in config.py. Anything the user changes (hotkey rebinds, window
position after dragging, opacity tweaks) is written here so it survives restarts.
"""
import json
from pathlib import Path


class Settings:
    def __init__(self, path: Path, defaults: dict):
        self.path = Path(path)
        self._defaults = defaults
        self._data = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            # Corrupt or unreadable — start fresh rather than crash.
            return {}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    # ----- hotkeys -----
    def get_hotkey(self, action: str) -> str:
        overrides = self._data.get("hotkeys", {})
        return overrides.get(action) or self._defaults["hotkeys"].get(action, "")

    def get_all_hotkeys(self) -> dict:
        merged = dict(self._defaults["hotkeys"])
        merged.update(self._data.get("hotkeys", {}))
        return merged

    def set_hotkey(self, action: str, combo: str) -> None:
        self._data.setdefault("hotkeys", {})[action] = combo
        self._save()

    # ----- window -----
    def get_window_position(self):
        return self._data.get("window_position")

    def set_window_position(self, x: int, y: int) -> None:
        self._data["window_position"] = [int(x), int(y)]
        self._save()

    def get_opacity(self) -> float:
        v = self._data.get("opacity")
        return float(v) if v is not None else float(self._defaults["opacity"])
