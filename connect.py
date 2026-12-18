"""Interactive installation of the local Perch tool. Run from the extracted source."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import venv
import zipfile

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
SKILL = ROOT / "skills/perch/SKILL.md"


def configure(target, existing):
    command = str(PYTHON)
    args = ["-I", "-m", "perch.bridge"]
    if target == "1":
        doc = json.loads(existing or "{}")
        servers = doc.setdefault("mcpServers", {})
        new = dict(command=command, args=args)
        if "perch" in servers and servers["perch"] != new:
            raise ValueError("A different perch server is already configured.")
        servers["perch"] = new
        return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    servers = tomllib.loads(existing).get("mcp_servers", {})
    if "perch" in servers:
        old = servers["perch"]
        if old.get("command") != command or old.get("args") != args:
            raise ValueError("A different perch server is already configured.")
        return existing
    updated = existing + (
        "\n[mcp_servers.perch]\n"
        f"command = {json.dumps(command, ensure_ascii=False)}\n"
        'args = ["-I", "-m", "perch.bridge"]\n'
        "tool_timeout_sec = 90\n"
    )
    tomllib.loads(updated)
    return updated


def main():
    target = input("Connect Perch to [1] Claude Desktop or [2] Codex? ").strip()
    home = Path.home()
    if target == "1":
        if sys.platform == "win32":
            folder = Path(os.environ["APPDATA"]) / "Claude"
        elif sys.platform == "darwin":
            folder = home / "Library/Application Support/Claude"
        else:
            sys.exit("Use Codex on Linux or follow docs/bridge.md in a compatible host.")
        config = folder / "claude_desktop_config.json"
        skill = ROOT / "Perch-Skill.zip"
    elif target == "2":
        config = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "config.toml"
        skill = home / ".agents/skills/perch/SKILL.md"
        if skill.exists() and skill.read_bytes() != SKILL.read_bytes():
            sys.exit(f"Review the existing skill at {skill} first.")
    else:
        sys.exit("Cancelled.")
    if config.is_symlink() or skill.is_symlink():
        sys.exit("Use the manual setup for linked files.")
    before = config.read_bytes() if config.exists() else b""
    updated = configure(target, before.decode("utf-8-sig"))
    print(f"Install into {VENV}\nRegister local tools in {config}\nSkill destination {skill}")
    if input("Close your AI app, then type yes to continue: ").strip().lower() != "yes":
        return
    if not PYTHON.exists():
        venv.create(VENV, with_pip=True)
    subprocess.run([str(PYTHON), "-m", "pip", "install", ".[bridge]"], cwd=ROOT, check=True)
    config.parent.mkdir(parents=True, exist_ok=True)
    if (config.read_bytes() if config.exists() else b"") != before:
        sys.exit("Configuration changed during setup. Run again.")
    if config.exists() and before != updated.encode():
        backup = config.with_name(config.name + ".before-perch")
        if not backup.exists():
            shutil.copy2(config, backup)
    with tempfile.NamedTemporaryFile(dir=config.parent, delete=False) as tmp:
        tmp.write(updated.encode())
    os.replace(tmp.name, config)
    if target == "1":
        with zipfile.ZipFile(skill, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(SKILL, "perch/SKILL.md")
        print(f"Upload {skill} as a custom skill in Claude if supported.")
    else:
        skill.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SKILL, skill)
    print("Restart your AI app and ask it to open Perch for a floating chat.")


if __name__ == "__main__":
    main()
