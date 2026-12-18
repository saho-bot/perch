"""Native floating window. All Qt state belongs to the main thread."""
from html import escape
import os
import sys
from threading import Thread

from PySide6.QtCore import QObject, QPoint, Qt, QTimer, Signal, Slot
from PySide6.QtGui import QPixmap, QShortcut
from PySide6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QStackedLayout, QTextEdit,
    QVBoxLayout, QWidget,
)

from .capture import FIT, SMOOTH, review
from .providers import KEYS, MODELS, ProviderError, answer
from .theme import STYLE
from .widgets import Composer, Connection, Handle, button, icon, label


class Replies(QObject):
    done = Signal(int, str, str)


def fetch(bus, ticket, *args):
    try:
        result = answer(*args)
    except ProviderError as error:
        bus.done.emit(ticket, "", str(error))
    except Exception:
        bus.done.emit(ticket, "", "Unexpected reply. Check your connection and model ID.")
    else:
        bus.done.emit(ticket, result, "")


class Perch(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("Perch")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.bus = Replies()
        self.bus.done.connect(self.received)
        self.keys = {p: os.getenv(k, "") for p, k in KEYS.items()}
        self.provider = next((p for p, key in self.keys.items() if key), "Ollama")
        self.model = MODELS[self.provider][0]
        self.turns = []
        self.image = None
        self.ticket = 0
        self.busy = False
        self.stack = QStackedLayout(self)
        self.stack.setContentsMargins(0, 0, 0, 0)
        self.stack.setSizeConstraint(QStackedLayout.SizeConstraint.SetNoConstraint)
        self.panel = QFrame()
        self.panel.setObjectName("shell")
        self.stack.addWidget(self.panel)
        self.orb = Handle(True)
        self.orb.clicked.connect(self.toggle)
        self.stack.addWidget(self.orb)
        box = QVBoxLayout(self.panel)
        box.setContentsMargins(15, 14, 15, 15)
        box.setSpacing(9)

        def row(*children):
            layout = QHBoxLayout()
            layout.setSpacing(6)
            for child in children:
                if child is None:
                    layout.addStretch()
                else:
                    layout.addWidget(child)
            box.addLayout(layout)

        title = Handle()
        title.clicked.connect(self.toggle)
        self.new_chat = button("New", self.reset)
        row(title, None, self.new_chat, button("Hide", self.toggle), button("Quit", self.close))
        self.connection = button("", self.configure)
        box.addWidget(self.connection)
        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.setAcceptRichText(False)
        self.chat.setPlaceholderText("What are you working on?\n\nAsk a question, or use Snip to show me part of your screen.")
        box.addWidget(self.chat, 1)
        self.copy = button("Copy reply", self.copy_reply)
        self.state = label("", "state")
        row(self.state, None, self.copy)
        self.preview = button("Remove", self.clear_image)
        self.thumbnail = QLabel()
        self.thumbnail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row(self.thumbnail, None, self.preview)
        self.composer = Composer()
        self.composer.setFixedHeight(76)
        self.composer.setPlaceholderText("Ask anything…   Shift + Enter for a new line")
        if sys.platform == "win32":
            self.composer.setPlaceholderText("Ask anything…   Win + H to dictate")
        self.composer.submit.connect(self.send)
        box.addWidget(self.composer)
        self.snip = button("Snip", self.capture)
        self.paste = button("Paste image", self.paste_image)
        self.go = button("Ask", self.action, True)
        row(self.snip, self.paste, None, self.go)
        self.note = label("")
        box.addWidget(self.note)
        self.shortcuts = []
        for key, call in [("Esc", self.toggle), ("Ctrl+N", self.reset),
                          ("Ctrl+Shift+S", self.capture), ("Ctrl+,", self.configure)]:
            self.shortcuts.append(QShortcut(key, self, activated=call))
        self.reset()
        area = self.screen().availableGeometry()
        self.setFixedSize(398, max(380, min(585, area.height() - 12)))
        self.move(area.right() - self.width() - 24, area.bottom() - self.height() - 24)
        self.fit()
        self.hotkey = False
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes

            register = ctypes.windll.user32.RegisterHotKey
            register.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
            # MOD_NOREPEAT | MOD_CONTROL | MOD_ALT, VK_SPACE
            self.hotkey = bool(register(int(self.winId()), 101, 0x4003, 0x20))
            if self.hotkey:
                self.note.setText("Ctrl + Alt + Space to summon Perch  ·  Win + H to dictate")
            else:
                self.note.setText("Shortcut unavailable. Click the Perch button to open.")

    def nativeEvent(self, event_type, message):
        if sys.platform == "win32" and bytes(event_type) == b"windows_generic_MSG":
            from ctypes import wintypes
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == 0x0312 and msg.wParam == 101:
                if self.isVisible() and not QApplication.activeModalWidget():
                    QTimer.singleShot(0, self.summon)
                return True, 0
        return super().nativeEvent(event_type, message)

    def summon(self):
        if self.stack.currentIndex() or self.isActiveWindow():
            self.toggle()
        self.raise_()
        self.activateWindow()
        if not self.stack.currentIndex():
            self.composer.setFocus()

    def closeEvent(self, event):
        if self.hotkey:
            import ctypes
            ctypes.windll.user32.UnregisterHotKey(ctypes.c_void_p(int(self.winId())), 101)
        super().closeEvent(event)

    def fit(self):
        screen = QApplication.screenAt(self.geometry().center()) or self.screen()
        area = screen.availableGeometry()
        self.move(max(area.left(), min(self.x(), area.right() - self.width() + 1)),
                  max(area.top(), min(self.y(), area.bottom() - self.height() + 1)))

    def toggle(self):
        edge = self.geometry().bottomRight()
        collapse = self.stack.currentIndex() == 0
        self.stack.setCurrentIndex(1 if collapse else 0)
        height = min(585, self.screen().availableGeometry().height() - 12)
        self.setFixedSize(56 if collapse else 398, 56 if collapse else max(380, height))
        self.move(edge - QPoint(self.width() - 1, self.height() - 1))
        self.fit()
        if not collapse:
            self.composer.setFocus()

    def configure(self):
        if self.busy:
            return
        form = Connection(self)
        if form.exec():
            provider, model = form.provider.currentText(), form.model.currentText().strip()
            if provider in KEYS:
                self.keys[provider] = form.key.text().strip()
            if (provider, model) != (self.provider, self.model):
                self.provider, self.model = provider, model
                self.reset()
            self.composer.setFocus()
        form.deleteLater()

    def refresh(self):
        self.connection.setText(f"{self.provider}   /   {self.model[:23]}     ▾")
        self.connection.setToolTip("Change connection  ·  " + self.model)
        for item in (self.composer, self.snip, self.paste, self.connection):
            item.setEnabled(not self.busy)
        self.go.setText("Stop" if self.busy else ("Send + image" if self.image else "Ask"))
        self.copy.setEnabled(bool(self.turns))
        self.preview.setVisible(bool(self.image))
        self.thumbnail.setVisible(bool(self.image))
        if self.image:
            pix = QPixmap()
            pix.loadFromData(self.image)
            self.thumbnail.setPixmap(pix.scaled(215, 66, FIT, SMOOTH))
        else:
            self.thumbnail.clear()
        state = "One image attached" if self.image else "Text only"
        self.state.setText("Waiting for reply…" if self.busy else "●  " + state)
        self.note.setText("Stop discards the reply. The request has left Perch." if self.busy
                          else f"To {self.provider}  ·  Up to 4 prior text exchanges")
        self.chat.setHtml("".join(
            f'<p style="color:#{color}"><b>{who}</b></p>'
            f'<p style="white-space:pre-wrap;line-height:125%">{escape(body)}</p>'
            for who, color, body in self.entries))
        self.chat.verticalScrollBar().setValue(self.chat.verticalScrollBar().maximum())

    def reset(self):
        self.ticket += 1
        self.busy = False
        self.turns.clear()
        self.entries = []
        self.composer.clear()
        self.clear_image()

    def clear_image(self):
        self.image = None
        self.refresh()

    def copy_reply(self):
        if self.turns:
            QApplication.clipboard().setText(self.turns[-1][1])
            self.note.setText("Reply copied to the system clipboard.")

    def capture(self):
        if self.busy or self.stack.currentIndex():
            return
        screen = self.screen()
        self.hide()
        QTimer.singleShot(240, lambda: self.attach(screen))

    def paste_image(self):
        self.attach(self.screen(), QApplication.clipboard().image())

    def attach(self, screen, image=None):
        self.clear_image()
        try:
            self.image = review(screen, image)
            self.refresh()
        except (ValueError, RuntimeError) as error:
            self.note.setText(str(error))
        finally:
            self.show()
            self.raise_()
            self.activateWindow()
            self.composer.setFocus()

    def action(self):
        if self.busy:
            self.ticket += 1
            self.busy = False
            self.entries.pop()
            self.refresh()
            self.note.setText("Reply discarded. Attach again to send another screenshot.")
        else:
            self.send()

    def send(self):
        if self.busy or self.stack.currentIndex():
            return
        prompt = self.composer.toPlainText().strip()
        if not prompt or len(prompt) > 12000:
            self.note.setText("Write a question of 1–12,000 characters.")
            return
        if self.provider in KEYS and not self.keys.get(self.provider):
            self.configure()
            return
        self.ticket += 1
        self.busy = True
        png, self.image = self.image, None
        self.entries.append(("You  +  image" if png else "You", "ffb079", prompt))
        self.refresh()
        self.dispatch(prompt, png)

    def dispatch(self, prompt, png):
        args = (self.bus, self.ticket, self.provider, self.model,
                self.keys.get(self.provider), self.turns[-8:], prompt, png)
        Thread(target=fetch, args=args, daemon=True).start()

    @Slot(int, str, str)
    def received(self, ticket, text, error):
        if ticket != self.ticket:
            return
        self.busy = False
        if error:
            self.entries.pop()
        else:
            prompt = self.entries[-1][2]
            self.turns.extend([("user", prompt), ("assistant", text)])
            self.turns = self.turns[-8:]
            self.entries.append((self.provider, "a7e5c8", text))
            self.entries = self.entries[-40:]
            self.composer.clear()
        self.refresh()
        if error:
            self.note.setText(error + " Reattach any image.")
        self.composer.setFocus()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    app.setWindowIcon(icon())
    window = Perch()
    window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    window.destroyed.connect(app.quit)
    window.show()
    window.composer.setFocus()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
