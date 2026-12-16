import importlib
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path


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
    ("cv2", "opencv-python"),
    ("mss", "mss"),
    ("numpy", "numpy"),
])

try:
    import cv2  # noqa: E402
    import mss  # noqa: E402
    import numpy as np  # noqa: E402

    _RECORDER_DEPS_OK = True
    _RECORDER_IMPORT_ERR = ""
except Exception as exc:
    _RECORDER_DEPS_OK = False
    _RECORDER_IMPORT_ERR = str(exc)


class ScreenRecorder:
    def __init__(self, fps: float = 15.0):
        self.fps = fps
        self._recording = False
        self._paused = False
        self._thread = None
        self._output_path = None

    def start(self) -> str:
        if not _RECORDER_DEPS_OK:
            return f"Missing recording dependencies ({_RECORDER_IMPORT_ERR})."
        if self._recording:
            return f"Already recording to {self._output_path}"

        downloads = Path.home() / "Downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._output_path = str(downloads / f"jarvis_capture_{stamp}.mp4")

        self._recording = True
        self._paused = False
        self._thread = threading.Thread(target=self._record_loop, daemon=True)
        self._thread.start()
        return f"Started recording: {self._output_path}"

    def pause(self) -> str:
        if not self._recording:
            return "No active recording to pause."
        self._paused = True
        return "Recording paused."

    def resume(self) -> str:
        if not self._recording:
            return "No active recording to resume."
        self._paused = False
        return "Recording resumed."

    def stop(self) -> str:
        if not self._recording:
            return "No active recording to stop."
        self._recording = False
        if self._thread:
            self._thread.join(timeout=3.0)
        return f"Saved recording to {self._output_path}"

    def _record_loop(self):
        interval = 1.0 / max(self.fps, 1.0)
        writer = None
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                width, height = monitor["width"], monitor["height"]
                writer = cv2.VideoWriter(
                    self._output_path, fourcc, self.fps, (width, height)
                )

                while self._recording:
                    if self._paused:
                        time.sleep(0.1)
                        continue
                    t0 = time.perf_counter()
                    frame = np.array(sct.grab(monitor))
                    bgr = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                    writer.write(bgr)
                    elapsed = time.perf_counter() - t0
                    if elapsed < interval:
                        time.sleep(interval - elapsed)
        finally:
            if writer:
                writer.release()
            self._recording = False
            self._paused = False


recorder = ScreenRecorder()


def run(action: str = "start") -> str:
    cmd = (action or "start").strip().lower()
    if cmd == "start":
        return recorder.start()
    if cmd == "pause":
        return recorder.pause()
    if cmd == "resume":
        return recorder.resume()
    if cmd == "stop":
        return recorder.stop()
    return f"Unknown recorder action '{action}'. Use start, pause, resume, or stop."
