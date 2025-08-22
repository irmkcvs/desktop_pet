import sys, os
from PyQt6.QtWidgets import QApplication, QLabel
from PyQt6.QtGui import QMovie
from PyQt6.QtCore import Qt, QPoint, QSize
import win32gui, win32con  # pip install pywin32

def resource_path(relative_path):
    """PyInstaller ile EXE içindeki dosya yolunu bulur"""
    try:
        # PyInstaller çalışıyorsa _MEIPASS dizinini kullan
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

gif_path = resource_path("pixel-cat.gif")

GIF_PATH = "pixel-cat.gif"
START_W  = 220
MARGIN   = 20

class DesktopPet(QLabel):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        # eski: self.movie = QMovie(GIF_PATH)
        self.movie = QMovie(resource_path("pixel-cat.gif"))
        if not self.movie.isValid():
            raise RuntimeError(f"GIF yüklenemedi: {os.path.abspath(GIF_PATH)}")
        self.setMovie(self.movie)
        self.movie.start()

        natural = self.movie.frameRect().size()
        w = START_W
        h = int(natural.height() * (w / max(1, natural.width())))
        self.movie.setScaledSize(QSize(w, h))
        self.resize(w, h)

        geo = QApplication.primaryScreen().availableGeometry()
        self.move(geo.right() - w - MARGIN, geo.bottom() - h - MARGIN)

        self._drag_offset = QPoint()
        self.show()

        # HWND alıp sadece bir kere alta indir
        hwnd = int(self.winId())
        win32gui.SetWindowPos(
            hwnd, win32con.HWND_BOTTOM,
            0, 0, 0, 0,
            win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE | win32con.SWP_NOOWNERZORDER
        )

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag_offset)

    def wheelEvent(self, e):
        if e.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = e.angleDelta().y()
            factor = 1.12 if delta > 0 else 0.89
            cur = self.movie.scaledSize()
            if not cur.isValid() or cur.width() == 0:
                cur = self.movie.frameRect().size()
            new = QSize(max(48, int(cur.width()*factor)), max(48, int(cur.height()*factor)))
            self.movie.setScaledSize(new)
            self.resize(new)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pet = DesktopPet()
    sys.exit(app.exec())


