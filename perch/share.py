"""The MCP client cannot select a screen or approve the preview."""
import sys

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QVBoxLayout

from .capture import review
from .theme import STYLE
from .widgets import button, icon, label


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(icon())
    app.setStyleSheet(STYLE)
    dialog = QDialog()
    dialog.setWindowTitle("Perch  /  Screen request")
    dialog.setFixedWidth(390)
    layout = QVBoxLayout(dialog)
    layout.addWidget(label("Share with the requesting MCP client?", "brand"))
    layout.addWidget(label(
        "Only continue if you just requested a screenshot in your AI app. "
        "Perch cannot verify which chat asked. You can crop or cancel before sharing."))
    screens = app.screens()
    choice = QComboBox()
    for i, screen in enumerate(screens):
        choice.addItem(f"Display {i+1}  ·  {screen.name()}")
    layout.addWidget(choice)
    layout.addWidget(button("Take a screenshot for review", dialog.accept, True))
    layout.addWidget(button("Decline", dialog.reject))
    if not dialog.exec():
        return
    pause = QEventLoop()
    QTimer.singleShot(250, pause.quit)
    pause.exec()
    try:
        png = review(screens[choice.currentIndex()], destination="Share with MCP client")
    except (RuntimeError, ValueError):
        return
    if png:
        sys.stdout.buffer.write(png)


if __name__ == "__main__":
    main()
