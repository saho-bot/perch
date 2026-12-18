import os
from PySide6.QtCore import QPoint, QRectF, Qt, QSize, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap, QPolygon
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QVBoxLayout,
)
from .providers import KEYS, MODELS


def icon():
    pix = QPixmap(96, 96)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)
    # Mirror docs/perch-mark.svg. The tail stays readable at tray size.
    p.setBrush(QColor("#ff9b21"))
    p.drawPolygon(QPolygon([QPoint(77, 31), QPoint(96, 38), QPoint(76, 47)]))
    p.setBrush(QColor("#0c1231"))
    p.drawPolygon(QPolygon([QPoint(25, 52), QPoint(2, 82), QPoint(51, 67)]))
    p.drawEllipse(QRectF(22, 14, 62, 66))
    p.setBrush(QColor("#ffffff"))
    p.drawEllipse(QRectF(65, 29, 8.6, 8.6))
    p.end()
    return QIcon(pix)


def button(name, callback, primary=False):
    b = QPushButton(name)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.clicked.connect(callback)
    if primary:
        b.setObjectName("primary")
    b.setAutoDefault(False)
    return b


def label(text, style="muted"):
    item = QLabel()
    item.setObjectName(style)
    item.setTextFormat(Qt.TextFormat.PlainText)
    item.setText(text)
    item.setWordWrap(True)
    return item


class Handle(QPushButton):
    """A drag that exceeds the platform threshold never activates a click."""
    def __init__(self, small=False):
        super().__init__("" if small else "  Perch")
        self.setIcon(QApplication.windowIcon())
        self.setIconSize(QSize(34, 34) if small else QSize(24, 24))
        self.setObjectName("orb" if small else "handle")
        self.setToolTip("Drag to move  ·  Click to expand or collapse")
        self.setAccessibleName("Toggle Perch")
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.origin = None

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.origin = e.globalPosition().toPoint()
            self.anchor = self.window().pos()
            self.dragged = False
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.origin is None:
            return
        delta = e.globalPosition().toPoint() - self.origin
        if delta.manhattanLength() >= QApplication.startDragDistance():
            self.dragged = True
        if self.dragged:
            self.window().move(self.anchor + delta)

    def mouseReleaseEvent(self, e):
        if self.origin is not None:
            self.origin = None
            if self.dragged:
                self.setDown(False)
                self.window().fit()
                return
        super().mouseReleaseEvent(e)


class Composer(QPlainTextEdit):
    submit = Signal()

    def keyPressEvent(self, event):
        if (event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return)
                and not event.modifiers()):
            if not event.isAutoRepeat():
                self.submit.emit()
            return
        super().keyPressEvent(event)


class Connection(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle("Perch  /  Connection")
        self.setMinimumWidth(350)
        box = QVBoxLayout(self)
        box.setSpacing(10)
        self.provider = QComboBox()
        self.provider.addItems(list(MODELS))
        self.provider.setCurrentText(window.provider)
        self.model = QComboBox()
        self.model.setEditable(True)
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.key.setPlaceholderText("API key for this session")
        self.help = label("")
        self.warning = label("Changing provider or model starts a fresh chat.")
        for caption, field in (("Provider", self.provider), ("Model ID", self.model)):
            box.addWidget(label(caption))
            box.addWidget(field)
        box.addWidget(self.key)
        box.addWidget(self.help)
        box.addWidget(self.warning)
        box.addWidget(button("Use connection", self.save, True))
        self.provider.currentTextChanged.connect(self.refresh)
        self.refresh(self.provider.currentText())

    def refresh(self, name):
        self.model.clear()
        self.model.addItems(MODELS[name])
        current = self.parentWidget()
        if name == current.provider:
            self.model.setCurrentText(current.model)
        self.key.clear()
        self.key.setVisible(name in KEYS)
        if name in KEYS:
            self.key.setText(current.keys.get(name, os.getenv(KEYS[name], "")))
            self.help.setText(f"Use {KEYS[name]} or paste a key. API usage can cost money. "
                              "Perch keeps pasted keys in memory until you quit.")
        else:
            self.help.setText("Start Ollama on this computer and install a vision model. "
                              "Use a local model to keep requests on device.")

    def save(self):
        name, model = self.provider.currentText(), self.model.currentText().strip()
        key = self.key.text().strip()
        if not model or len(model) > 160 or model.startswith(("sk-", "Bearer ")):
            self.warning.setText("Enter a model ID in the model field.")
            return
        if name in KEYS and (not key or not key.isascii() or not key.isprintable()):
            self.warning.setText("Enter a valid API key.")
            return
        self.accept()
