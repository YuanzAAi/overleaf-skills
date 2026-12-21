#!/usr/bin/env python3
"""Install the Overleaf skill for Codex, Claude Code or Antigravity."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import ssl
import sys
import tempfile
import urllib.request
import zipfile


REPOSITORY = "YuanzAAi/overleaf-skills"
AGENTS = {"codex": ".codex", "claude": ".claude", "antigravity": ".gemini/config"}
SCRIPT = "scripts/overleaf_skill.py"
FILES = ("SKILL.md", SCRIPT, "install.py", "LICENSE")
MARKER = ".overleaf-skill.json"


def matches(path, data):
    return path.is_file() and path.stat().st_size == len(data) and path.read_bytes() == data


def install(agent, update=False, uninstall=False):
    root = Path.home().resolve()
    native = {key: root / folder / "skills/overleaf-skills" for key, folder in AGENTS.items()}
    variable = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR"}.get(agent)
    custom = variable and os.environ.get(variable)
    home = Path(custom).expanduser() if custom else root / AGENTS[agent]
    target = home.resolve() / "skills/overleaf-skills"
    skills = target.parent
    files = (*FILES, "agents/openai.yaml") if agent == "codex" else FILES
    if target.is_symlink() or target.resolve() != target:
        raise ValueError(f"Refusing a linked skill directory: {target}")
    scripts = target / "scripts"
    source = scripts.resolve()
    managed = (*files, MARKER)
    owner = None
    if source != scripts:
        owner = next((key for key, path in native.items() if path / "scripts" == source), None)
        if target != native[agent] or not owner or (target / SCRIPT).resolve() != source / "overleaf_skill.py":
            raise ValueError(f"Refusing a linked skill file: {target / SCRIPT}")
        managed = tuple(name for name in managed if name != SCRIPT)
    for name in managed:
        path = target / name
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Refusing a linked skill file: {path}")
    if uninstall:
        if not target.exists():
            print("Overleaf skill is not installed.")
            return
        for key, path in native.items():
            if (path / "SKILL.md").is_file() and path.resolve() != target and (path / "scripts").resolve() == scripts:
                raise ValueError(f"Cannot uninstall: {key} uses these scripts.")
        for name in managed:
            (target / name).unlink(missing_ok=True)
        for directory in (scripts, target / "agents", target):
            if directory.resolve() == directory and directory.is_dir() and not any(directory.iterdir()):
                directory.rmdir()
        print(f"Removed skill files from {target}; credential state and caches were kept.")
        return
    if not update and (target / "SKILL.md").is_file() and (target / SCRIPT).is_file():
        print(f"Already installed: {target}. Use --update to replace skill files.")
        return
    url = f"https://codeload.github.com/{REPOSITORY}/zip/refs/heads/main"
    request = urllib.request.Request(url, headers={"User-Agent": "overleaf-skills-installer"})
    context = ssl.create_default_context()
    if sys.platform == "win32" and not os.environ.get("SSL_CERT_FILE"):
        # 部分 Windows Python 发行版的证书包不在 OpenSSL 默认路径中。
        bundle = Path(sys.base_prefix) / "Library/ssl/cert.pem"
        if bundle.is_file():
            context.load_verify_locations(cafile=str(bundle))
    with urllib.request.urlopen(request, timeout=60, context=context) as response:
        payload = response.read(5 * 1024 * 1024 + 1)
    if len(payload) > 5 * 1024 * 1024:
        raise ValueError("Skill download is unexpectedly large")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        content = {}
        for name in files:
            entry = archive.getinfo(f"overleaf-skills-main/{name}")
            if entry.file_size > 1024 * 1024:
                raise ValueError(f"Skill file is unexpectedly large: {name}")
            content[name] = archive.read(entry)
    if agent == "claude":
        text = content["SKILL.md"].decode("utf-8")
        text = text.replace("\n---\n", "\nallowed-tools: Bash, Read, Write, Edit, Grep, Glob\n---\n", 1)
        content["SKILL.md"] = text.encode("utf-8")
    compile(content[SCRIPT], "overleaf_skill.py", "exec")
    if owner and not matches(target / SCRIPT, content.pop(SCRIPT)):
        raise ValueError(f"Update the shared scripts in {owner} first.")
    metadata = {"repository": REPOSITORY, "agent": agent,
                "files": {name: hashlib.sha256(data).hexdigest() for name, data in content.items()}}
    content[MARKER] = (json.dumps(metadata, indent=2) + "\n").encode()
    for name, data in list(content.items()):
        path = target / name
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Refusing a linked skill file: {path}")
        if matches(path, data):
            del content[name]
        elif not update and path.exists() and not (target / MARKER).is_file():
            raise ValueError(f"Existing file differs: {path}. Use --update to replace skill files.")
    if not content:
        print("Overleaf skill is up to date.")
        return
    skills.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".overleaf-skills-", dir=skills) as temporary:
        staging = Path(temporary)
        for name, data in content.items():
            path = staging / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        target.mkdir(exist_ok=True)
        for name in content:
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging / name, path)
    print(f"Installed Overleaf skill for {agent}: {target}")
    print("Restart the assistant session to discover the skill. Existing credentials were kept.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=AGENTS, required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--update", action="store_true")
    action.add_argument("--uninstall", action="store_true")
    args = parser.parse_args()
    try:
        install(args.agent, args.update, args.uninstall)
    except (OSError, ValueError, KeyError, SyntaxError, zipfile.BadZipFile) as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
