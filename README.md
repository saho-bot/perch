![Perch. Ask about the part of your screen you choose.](docs/perch.svg)

# Perch

A tiny desktop chat that stays above your work. Drag it to a corner, ask a question, then fold it back into a button.

**[Download source ZIP](https://github.com/saho-bot/perch/archive/refs/heads/main.zip)** · [Connect a desktop AI app](docs/bridge.md) · [Privacy](#what-leaves-your-computer) · [Contribute](CONTRIBUTING.md)

Early source release · Python 3.11–3.14 · MIT

## Try it in a minute

Picture a spreadsheet with a broken formula and a column of customer names. Click **Snip**, drag around the formula, black out anything private and choose **Attach once**. Ask “Why does this return zero?” Review the thumbnail and press **Send + image**. The next question starts in **Text only** mode.

1. Install [Python](https://www.python.org/downloads/) and extract the ZIP. Python 3.12 is a good starting point.
2. On Windows, double-click **Start Perch.cmd**. On macOS or Linux, open a terminal in the folder and run `sh start.command`. The first launch downloads dependencies into a private virtual environment.
3. Click the model name at the top. Choose a provider below, then type a question. Enter sends and Shift + Enter adds a line.

| Connection | What you need | Where answers appear |
| --- | --- | --- |
| Ollama | Install [Ollama](https://ollama.com/download), start it and run `ollama pull gemma3:4b`. Choose the same model in Perch. | Perch, with local inference for local models |
| OpenAI | An [API key](https://platform.openai.com/api-keys) or `OPENAI_API_KEY` | Perch |
| Claude | An [Anthropic API key](https://platform.claude.com/) or `ANTHROPIC_API_KEY` | Perch |
| Claude Desktop or Codex | [Optional MCP tool](docs/bridge.md) and a compatible host | Your existing AI chat |

The code is free. Provider APIs may charge separately from chat plans. The widget uses API access or Ollama. It does not import browser cookies or sign into an existing ChatGPT or Claude session. The optional bridge lets the host request a single reviewed image using its own connection.

## Make it yours

- **Move** by dragging the Perch logo or collapsed button. Click it to switch sizes. Drag to another monitor to change which screen Snip uses.
- **Summon** with Ctrl + Alt + Space on Windows when the shortcut is available. It never captures an image. Click the button on other platforms.
- **Dictate** into the question box with Windows + H or system dictation on macOS. Your operating system handles speech.
- **Switch models** by selecting a preset or entering a model ID. Choose a vision model for screenshots. Changing models resets the chat and pending attachment.
- **While focused** use Ctrl + Shift + S to snip, Ctrl + N for a fresh chat, Ctrl + comma for connection settings, or Escape to collapse. Qt uses Command on macOS for Ctrl shortcuts.
- **Paste image** reads an image from the clipboard only on that click. This is useful on Wayland and with built-in screen clipping tools.

## What leaves your computer

| Action | Data flow |
| --- | --- |
| Idle, move, collapse | No screen capture or model request. Hiding preserves the pending draft. |
| Snip | Takes one local snapshot of the widget's display. Crop or paint opaque rectangles in memory. Cancel discards it. |
| Attach once | Holds a PNG preview in memory. The longer edge is limited to 1,800 pixels. Remove clears it. |
| Ask or Send + image | Sends your prompt, up to four previous text exchanges, and only the current attachment to the selected provider. |
| Stop | Ignores the pending response. The provider may still process and bill the request. |
| New | Clears chat, draft and attachment. Keys stay in memory until quit. |

A reply may quote text from an image. Start a new chat before changing topics if that matters. Perch saves no chat log, keys or screenshots to disk and includes no analytics. Your clipboard, operating system, MCP host and model provider have their own retention settings. The Ollama connection goes to `127.0.0.1:11434`. Choose an installed local model if you want offline use.

## Platform notes

Windows is the primary target. macOS may require Screen & System Audio Recording permission for your terminal or app. On Linux, capture and always-on-top depend on the compositor. Use a system screenshot and **Paste image** if the preview is blank. Protected windows may appear black. Perch cannot click, type in other apps or execute model output.

## Development

```sh
python -m venv .venv
# Activate with .venv\Scripts\activate on Windows or source .venv/bin/activate on Unix
python -m pip install -e ".[bridge,bundle]"
python -m perch
```

[Window and chat state](perch/app.py) · [Pixel selection](perch/capture.py) · [Provider payloads](perch/providers.py) · [MCP tool](perch/bridge.py)

Build a native folder on the target OS with `python -m PyInstaller --windowed --onedir --name Perch run.py`. The optional MCP tool runs separately from source. The [packaging workflow](.github/workflows/packages.yml) creates downloadable artifacts when dispatched and publishes archives plus checksums for version tags. Packages are unsigned. See [third-party notices](THIRD_PARTY.md).

If Perch saves you a tab switch, a star helps other people find it. [Open an issue](https://github.com/saho-bot/perch/issues) with the app, OS and workflow you want supported. Please leave out private screenshots and keys.
