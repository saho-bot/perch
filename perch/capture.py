"""A single display snapshot, local selection and irreversible pixel masking."""
from PySide6.QtCore import QByteArray, QBuffer, QIODevice, QRect, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

FIT = Qt.AspectRatioMode.KeepAspectRatio
SMOOTH = Qt.TransformationMode.SmoothTransformation


def encode(image):
    if max(image.width(), image.height()) > 1800:
        image = image.scaled(1800, 1800, FIT, SMOOTH)
    data = QByteArray()
    stream = QBuffer(data)
    stream.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(stream, "PNG"):
        raise ValueError("Could not encode the selection.")
    stream.close()
    return bytes(data)


class Canvas(QWidget):
    def __init__(self, image, parent):
        super().__init__(parent)
        self.image = image.convertToFormat(QImage.Format.Format_RGB32)
        self.image.setDevicePixelRatio(1)
        self.start = self.end = None
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setMinimumSize(240, 120)

    def frame(self):
        rect = QRect(self.rect())
        rect.setSize(self.image.size().scaled(self.size(), FIT))
        rect.moveCenter(self.rect().center())
        return rect

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#0e1016"))
        p.drawImage(self.frame(), self.image)
        if self.start is not None:
            rect = QRect(self.start, self.end).normalized()
            p.fillRect(rect, QColor(255, 171, 107, 50))
            p.setPen(QPen(QColor("#ffab6b"), 2))
            p.drawRect(rect)
        p.end()

    def mousePressEvent(self, event):
        point = event.position().toPoint()
        if event.button() == Qt.MouseButton.LeftButton and self.frame().contains(point):
            self.start = self.end = point

    def mouseMoveEvent(self, event):
        if self.start is not None:
            self.end = event.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.start is None:
            return
        f = self.frame()
        r = QRect(self.start, event.position().toPoint()).normalized().intersected(f)
        self.start = self.end = None
        self.update()
        if min(r.width(), r.height()) < 4:
            return
        sx, sy = self.image.width() / f.width(), self.image.height() / f.height()
        region = QRect(int((r.x() - f.x()) * sx), int((r.y() - f.y()) * sy),
                       max(1, round(r.width() * sx)), max(1, round(r.height() * sy)))
        if self.window().mask_button.isChecked():
            painter = QPainter(self.image)
            painter.fillRect(region.adjusted(-2, -2, 2, 2), QColor("#111111"))
            painter.end()
        else:
            self.image = self.image.copy(region)


class Review(QDialog):
    def __init__(self, image, screen, destination="Attach once"):
        super().__init__()
        self.setWindowTitle("Perch  /  Review screenshot")
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)
        box = QVBoxLayout(self)
        hint = QLabel("Drag to crop. Turn on Blackout and drag over anything private.")
        hint.setWordWrap(True)
        box.addWidget(hint)
        self.canvas = Canvas(image, self)
        box.addWidget(self.canvas, 1)
        controls = QHBoxLayout()
        self.mask_button = QPushButton("Blackout")
        self.mask_button.setCheckable(True)
        controls.addWidget(self.mask_button)
        controls.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        controls.addWidget(cancel)
        accept = QPushButton(destination)
        accept.setObjectName("primary")
        accept.clicked.connect(self.accept)
        controls.addWidget(accept)
        box.addLayout(controls)
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
        area = screen.availableGeometry()
        self.resize(min(1050, int(area.width() * .88)), min(740, int(area.height() * .83)))
        self.move(area.center() - self.rect().center())


def review(screen, image=None, destination="Attach once"):
    if image is None:
        image = screen.grabWindow(0).toImage()
    if image.isNull():
        raise ValueError("No image available. Check screen permissions or paste a screenshot.")
    dialog = Review(image, screen, destination)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        return encode(dialog.canvas.image)
    return None
