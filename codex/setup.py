"""Codex の下段表示だけを登録する。Python 3.11 以上。"""
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import tomllib

script = Path(__file__).resolve().with_name("compact_usage.py")
home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
config = home / "config.toml"
if config.is_symlink() or not script.is_file():
    sys.exit("設定のリンク先または表示スクリプトを確認してください。")
old = config.read_text() if config.exists() else ""
data = tomllib.loads(old)
provider = {"server": "compact-usage", "tool": "usage_footer"}
tui = data.setdefault("tui", {})
if tui.get("status_line_provider", provider) != provider:
    sys.exit("別の表示設定があるため変更しません。")
new = old
if "status_line_provider" not in tui:
    if "tui" not in tomllib.loads(old):
        new += "\n[tui]\n"
    new = re.sub(r"(?m)^\[tui\][ \t]*(?:#.*)?$", lambda m: m[0] +
                 '\nstatus_line_provider = { server = "compact-usage", tool = "usage_footer" }', new, count=1)
    tui["status_line_provider"] = provider

servers = data.setdefault("mcp_servers", {})
target = str(script)
args = ["-I", "-u", target]
entry = {"command": "/usr/bin/python3", "args": args}
existing = servers.get("compact-usage")
if existing is None:
    new += '\n[mcp_servers.compact-usage]\ncommand = "/usr/bin/python3"\nargs = ' + json.dumps(args, ensure_ascii=False) + '\n'
elif existing != entry:
    legacy = str(home / "compact_usage.py")
    if existing != dict(entry, args=["-I", "-u", legacy]) or new.count(json.dumps(legacy)) != 1:
        sys.exit("既存の compact-usage 設定を確認してください。")
    new = new.replace(json.dumps(legacy), json.dumps(target, ensure_ascii=False))
servers["compact-usage"] = entry
if tomllib.loads(new) != data:
    sys.exit("設定の差分が想定と異なるため変更しません。")
if new != old:
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=home, delete=False) as tmp:
        tmp.write(new)
    os.replace(tmp.name, config)
    print("Codex の下段表示を登録しました。")
