from PySide6.QtCore import QObject, QTimer, Signal


class Stopwatch(QObject):
    tick = Signal(int)

    def __init__(self):
        super().__init__()
        self._elapsed = 0
        self._running = False
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_timeout)

    def start(self):
        if not self._running:
            self._running = True
            self._timer.start()

    def stop(self):
        if self._running:
            self._running = False
            self._timer.stop()

    def reset(self):
        self._elapsed = 0
        self.tick.emit(self._elapsed)

    def _on_timeout(self):
        if self._running:
            self._elapsed += 1
            self.tick.emit(self._elapsed)

    @property
    def seconds(self) -> int:
        return self._elapsed
