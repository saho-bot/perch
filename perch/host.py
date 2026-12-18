"""Qt side of a host-managed chat. No API key, HTTP endpoint or desktop automation."""
from .app import Perch


class HostPanel(Perch):
    def __init__(self):
        self.channel = None
        self.pending = None
        self.closed = False
        super().__init__()
        self.keys.clear()
        self.provider = "MCP host"
        self.model = "Connected chat"
        self.new_chat.hide()
        self.chat.setPlaceholderText(
            "Your AI chat is listening for one message.\n\n"
            "Only send if you started this session. Snip lets you review an image first.")
        self.refresh()

    def configure(self):
        self.note.setText("Choose the model in your connected AI chat.")

    def reset(self):
        if not hasattr(self, "provider") or self.provider != "MCP host":
            super().reset()
        else:
            self.note.setText("Close this window to end the local session.")

    def refresh(self):
        super().refresh()
        self.connection.setText("Connected chat   /   MCP")
        self.connection.setToolTip("The requesting AI app receives each question.")
        self.go.setEnabled(self.channel is not None or self.busy)
        if self.busy:
            self.note.setText("Waiting for your connected chat to answer.")
        elif self.channel is not None:
            self.note.setText("Send once to the requesting MCP client.")
        else:
            self.note.setText("Paused. Ask your AI chat to resume Perch.")

    def invite(self, channel):
        self.channel = channel
        self.refresh()
        if self.stack.currentIndex():
            self.toggle()
        self.show()
        self.raise_()
        self.activateWindow()
        self.composer.setFocus()

    def dispatch(self, prompt, png):
        channel, self.channel = self.channel, None
        self.pending = channel.token
        channel.messages.put((prompt, png))
        self.refresh()

    def send(self):
        if self.channel and not self.channel.expired.is_set():
            super().send()

    def action(self):
        if self.busy:
            self.pending = None
        super().action()

    def closeEvent(self, event):
        self.closed = True
        if self.channel:
            self.channel.messages.put(None)
        self.channel = self.pending = None
        super().closeEvent(event)
