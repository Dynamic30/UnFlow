"""Floating recorder bar (WhisperFlow style).

A small frameless pill that sits near the bottom of the screen with animated
bars that react to the mic level.

Run `python ui.py` for a standalone demo with fake audio levels.
"""

import os
import sys

# Wayland can't position frameless windows; XWayland can.
if sys.platform.startswith("linux"):
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")

import math
import threading

from PySide6.QtCore import QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath
from PySide6.QtWidgets import QApplication, QWidget

BARS = 9
BAR_W = 4
BAR_GAP = 5
PAD = 16
CANCEL_W = 24
WIDTH = PAD * 2 + BARS * BAR_W + (BARS - 1) * BAR_GAP + CANCEL_W
HEIGHT = 36
MIN_H = 4
MAX_H = HEIGHT - 14
BOTTOM_MARGIN = 90
FPS = 60

BG = QColor(18, 18, 22, 230)
COLORS = {
    "idle": QColor(140, 140, 148),
    "recording": QColor(245, 245, 250),
    "thinking": QColor(110, 175, 255),
}

# Speech RMS is roughly 0.01-0.2, so lift it into a 0-1 range.
LEVEL_GAIN = 14.0


class Overlay(QWidget):
    """The bar itself. All setters are safe to call from any thread."""

    _level_sig = Signal(float)
    _state_sig = Signal(str)
    _quit_sig = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(WIDTH, HEIGHT)

        self.state = "idle"
        self.level = 0.0
        self._target = 0.0
        self._t = 0.0
        self._drag = None
        # Set when the user clicks the bar; poll this to stop recording.
        self.stop_requested = threading.Event()
        self.cancel_requested = threading.Event()  

        self._level_sig.connect(self._set_target)
        self._state_sig.connect(self._set_state)
        self._quit_sig.connect(QApplication.quit)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000 // FPS)

        self._place()

    # --- public API ---------------------------------------------------

    def set_level(self, rms):
        """Feed the current mic RMS (0.0-1.0-ish) from the audio thread."""
        self._level_sig.emit(float(rms))

    def set_state(self, state):
        """One of: idle, recording, thinking."""
        self._state_sig.emit(state)

    def quit(self):
        self._quit_sig.emit()

    # --- internals ----------------------------------------------------

    def _place(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(
            screen.center().x() - WIDTH // 2,
            screen.bottom() - HEIGHT - BOTTOM_MARGIN,
        )

    def _set_target(self, rms):
        self._target = min(1.0, rms * LEVEL_GAIN)

    def _set_state(self, state):
        self.state = state if state in COLORS else "idle"

    def _tick(self):
        self._t += 1.0 / FPS
        # Fast attack, slow release, so the bars feel like a real meter.
        smoothing = 0.5 if self._target > self.level else 0.12
        self.level += (self._target - self.level) * smoothing
        self.update()

    def _bar_height(self, i):
        if self.state == "idle":
            return MIN_H

        if self.state == "thinking":
            # A wave travelling across the bars while the model works.
            amp = 0.5 + 0.5 * math.sin(self._t * 5 - i * 0.7)
            return MIN_H + amp * (MAX_H - MIN_H) * 0.65

        # Recording: mic level, wobbled per bar and tallest in the middle.
        centre = (BARS - 1) / 2
        envelope = 1.0 - 0.45 * abs(i - centre) / centre
        wobble = 0.6 + 0.4 * math.sin(self._t * 7 + i * 1.3)
        return MIN_H + self.level * envelope * wobble * (MAX_H - MIN_H)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        pill = QPainterPath()
        pill.addRoundedRect(QRectF(self.rect()), HEIGHT / 2, HEIGHT / 2)
        painter.fillPath(pill, BG)

        colour = COLORS[self.state]
        for i in range(BARS):
            h = self._bar_height(i)
            x = PAD + i * (BAR_W + BAR_GAP)
            bar = QPainterPath()
            bar.addRoundedRect(
                QRectF(x, (HEIGHT - h) / 2, BAR_W, h), BAR_W / 2, BAR_W / 2
            )
            painter.fillPath(bar, colour)

        # Draw a red dustbin emoji in the reserved cancel zone (right side of pill)
        cancel_rect = QRectF(WIDTH - CANCEL_W - PAD / 2, 0, CANCEL_W, HEIGHT)
        painter.setPen(QColor(220, 60, 60))
        font = painter.font()
        font.setPointSize(14)
        painter.setFont(font)
        painter.drawText(cancel_rect, Qt.AlignCenter,"X")


    # Drag to move, click to stop.
    def mousePressEvent(self, event):
        self._drag = event.globalPosition().toPoint() - self.pos()
        self._moved = False

    def mouseMoveEvent(self, event):
        if self._drag is not None:
            self.move(event.globalPosition().toPoint() - self._drag)
            self._moved = True

    def mouseReleaseEvent(self, _event):
        if self._drag is not None and not self._moved:
            click_x = _event.position().x()  # NEW
            if click_x > WIDTH - CANCEL_W:   # NEW: clicked in the cancel zone
                self.cancel_requested.set()   # NEW
            else:
                self.stop_requested.set()
        self._drag = None


def run(worker):
    """Show the bar and run `worker(overlay)` on a background thread.

    Qt must own the main thread, so the pipeline goes into the worker.
    The app exits once the worker returns.
    """
    app = QApplication.instance() or QApplication(sys.argv)
    overlay = Overlay()
    overlay.show()

    def task():
        try:
            worker(overlay)
        finally:
            overlay.quit()

    threading.Thread(target=task, daemon=True).start()
    app.exec()


if __name__ == "__main__":
    import time

    def demo(overlay):
        overlay.set_state("recording")
        start = time.time()
        while time.time() - start < 8 and not overlay.stop_requested.is_set():
            # Fake speech: bursts of loudness with pauses between.
            t = time.time() - start
            overlay.set_level(abs(math.sin(t * 1.7)) ** 3 * 0.18)
            time.sleep(0.03)

        overlay.set_state("thinking")
        time.sleep(3)

    run(demo)
