from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt
from ...services.timer import Stopwatch


def _fmt(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


class TimerWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.sw = Stopwatch()

        layout = QVBoxLayout(self)
        self.label = QLabel(_fmt(0))
        self.label.setAlignment(Qt.AlignCenter)
        self.btn_start = QPushButton("Start")
        self.btn_stop = QPushButton("Stop")
        self.btn_reset = QPushButton("Reset")

        layout.addWidget(self.label)
        layout.addWidget(self.btn_start)
        layout.addWidget(self.btn_stop)
        layout.addWidget(self.btn_reset)

        self.btn_start.clicked.connect(self.sw.start)
        self.btn_stop.clicked.connect(self.sw.stop)
        self.btn_reset.clicked.connect(self.sw.reset)
        self.sw.tick.connect(lambda sec: self.label.setText(_fmt(sec)))
