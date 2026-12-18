# Connect a floating chat

The optional MCP server works with local stdio hosts that accept image results. It uses the host's selected model and credentials. There is no listening web server.

## Guided install

Install Python 3.12, extract Perch to a permanent folder, quit your host and run **Connect Perch.cmd** on Windows or `python3 connect.py` from that folder on macOS or Linux. The installer shows the paths before editing settings. It preserves other servers and backs up an existing configuration on first change. The Claude option targets the standard desktop config path. If your installation uses another location, use the manual instructions below.

- **Claude Desktop** on macOS or Windows. After setup, add the generated **Perch-Skill.zip** in Claude's custom skills area if available. The bridge also works by explicitly requesting the tools without uploading the instructions.
- **Codex** on a local desktop. Setup copies [the skill](../skills/perch/SKILL.md) to `~/.agents/skills/perch/`. Choose the model inside Codex. You can sign into Codex with ChatGPT. The normal ChatGPT web chat cannot run this local stdio server by uploading a ZIP.

Reopen the host. Try “Open Perch for a floating chat and keep it open for follow-ups.” Approve tools when your host prompts. Ask in the widget, attach a reviewed image if useful, and choose Send. The MCP host gets the question and optional image. Its answer returns as plain text via a matching turn ID. Perch does not send your standalone history.

A `perch_chat` invitation waits up to 45 seconds for a submission. The host calls `perch_reply` to display its answer. For continuous mode the skill requests up to five turns, subject to host limits. If paused, request another invitation in the host. Quit closes the local panel. Start a fresh conversation in the host to clear its context. Avoid simultaneous Perch conversations in the same server process.

To uninstall, remove only the `perch` server entry from your host's config and remove the installed Perch skill. Restart the host before deleting the extracted folder. The installer keeps the original configuration backup alongside the config file with a `.before-perch` suffix if it changed an existing file.

## Manual install

From the extracted Perch directory, install the bridge into a virtual environment. If the launcher already created `.venv`, skip the first line.

```sh
python -m venv .venv
# Windows
.venv\Scripts\python.exe -m pip install ".[bridge]"
# macOS or Linux
.venv/bin/python -m pip install ".[bridge]"
```

Use the full path to this environment's Python below. Keep the directory in place. The helper runs in isolated mode and requires the installed package.

### Claude Desktop

Merge the following entry into the desktop developer configuration. Replace the example path, preserve existing servers and restart the app. On macOS use a path such as `/Users/you/perch/.venv/bin/python`.

```json
{
  "mcpServers": {
    "perch": {
      "command": "C:\\Users\\you\\perch\\.venv\\Scripts\\python.exe",
      "args": ["-I", "-m", "perch.bridge"]
    }
  }
}
```

### Codex

Add this section to `~/.codex/config.toml` and restart Codex. On Windows use the full path to the virtual environment's python.exe in single quotes.

```toml
[mcp_servers.perch]
command = '/Users/you/perch/.venv/bin/python'
args = ["-I", "-m", "perch.bridge"]
tool_timeout_sec = 90
```

## Screenshot only

Ask your host “Use Perch once and explain the error I select.” Approve the tool in the host if prompted. Choose a display and click **Take a screenshot for review**. Crop or black out details, then choose **Share with MCP client**. Decline or cancel returns no pixels. Perch allows 75 seconds for the flow. Your host may time out earlier.

Only accept prompts you initiated. Perch cannot authenticate the active conversation. The tool supplies the selected image to the requesting client, which may retain or forward it. Remove the server entry and restart your client to disconnect. This configuration is for local MCP hosts and does not add a connector to the regular ChatGPT web chat.
