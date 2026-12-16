import importlib
import subprocess
import sys
import time


def _ensure_packages(packages: list[tuple[str, str]]) -> None:
    for import_name, pip_name in packages:
        try:
            importlib.import_module(import_name)
        except ImportError:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", pip_name],
                check=False,
            )


_ensure_packages([
    ("pyautogui", "pyautogui"),
    ("pygetwindow", "pygetwindow"),
])

try:
    import pyautogui  # noqa: E402
    import pygetwindow as gw  # noqa: E402

    _YT_DEPS_OK = True
    _YT_IMPORT_ERR = ""
except Exception as exc:
    _YT_DEPS_OK = False
    _YT_IMPORT_ERR = str(exc)

BROWSER_KEYWORDS = ("chrome", "edge", "brave", "firefox", "opera")


def _focus_browser() -> bool:
    for win in gw.getAllWindows():
        title = (win.title or "").lower()
        if any(b in title for b in BROWSER_KEYWORDS):
            try:
                if win.isMinimized:
                    win.restore()
                win.activate()
                time.sleep(0.15)
                return True
            except Exception:
                continue
    return False


def control_youtube(action: str = "play_pause") -> str:
    """Controls YouTube playback: play_pause, mute, fullscreen, forward, rewind, next_video."""
    if not _YT_DEPS_OK:
        return f"Missing YouTube controller packages ({_YT_IMPORT_ERR})."

    action = (action or "play_pause").strip().lower()
    _focus_browser()

    key_map = {
        "play_pause": ["space"],
        "play": ["space"],
        "pause": ["space"],
        "mute": ["m"],
        "fullscreen": ["f"],
        "forward": ["l"],
        "rewind": ["j"],
        "next_video": ["shift", "n"],
    }

    keys = key_map.get(action)
    if not keys:
        return f"Unsupported YouTube action: {action}"

    if len(keys) == 1:
        pyautogui.press(keys[0])
    else:
        pyautogui.hotkey(*keys)

    return f"Executed YouTube action: {action}"


def run(action: str = "play_pause") -> str:
    return control_youtube(action)
