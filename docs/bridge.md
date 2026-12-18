# Share one screenshot with a desktop chat

The optional local MCP server adds a single tool named `share_screen_once`. Use it from a host that accepts stdio tools and image results. The provider and the conversation stay in the host. There is no localhost web server.

## Install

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

## Use

Ask your host “Use Perch once and explain the error I select.” Approve the tool in the host if prompted. Choose a display and click **Take a screenshot for review**. Crop or black out details, then choose **Share with MCP client**. Decline or cancel returns no pixels. Perch allows 75 seconds for the flow. Your host may time out earlier.

Only accept prompts you initiated. Perch cannot authenticate the active conversation. The tool supplies the selected image to the requesting client, which may retain or forward it. Remove the server entry and restart your client to disconnect. This configuration is for local MCP hosts and does not add a connector to the regular ChatGPT web chat.
