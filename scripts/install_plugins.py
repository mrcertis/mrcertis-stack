#!/usr/bin/env python3
"""Turnkey plugin, CLI, and MCP installer for MrCertis Stack (dry-run by default)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "plugins.json"


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_version(text: str) -> tuple[int, int, int] | None:
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def detect_node_version() -> tuple[int, int, int] | None:
    node = shutil.which("node")
    if not node:
        return None
    try:
        out = subprocess.run([node, "--version"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return parse_version(out)


def run_cmd(cmd: list[str], apply: bool, cwd: Path | None = None, allow_fail: bool = False) -> bool:
    shown = " ".join(cmd)
    if not apply:
        print(f"DRY RUN CMD: {shown}")
        return True
    print(f"RUN: {shown}")
    proc = subprocess.run(cmd, cwd=cwd, check=False)
    if proc.returncode != 0:
        msg = f"Command failed (exit {proc.returncode}): {shown}"
        if allow_fail:
            print(f"WARN: {msg}", file=sys.stderr)
            return False
        raise RuntimeError(msg)
    return True


def backup_file(path: Path, backup_root: Path) -> None:
    if not path.is_file():
        return
    backup_root.mkdir(parents=True, mode=0o700, exist_ok=True)
    dst = backup_root / f"{path.parent.name}-{path.name}"
    if dst.exists():
        return  # Keep the original pre-install snapshot for this run.
    shutil.copyfile(path, dst)
    dst.chmod(0o600)


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.is_file() else 0o644
    fd, temporary = tempfile.mkstemp(prefix=".mrcertis-plugin-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def reject_symlinks(path: Path) -> None:
    for candidate in (path, *path.parents):
        if candidate.is_symlink():
            raise ValueError(f"Symlink requires manual review: {candidate}")


def merge_json_mcp(config_path: Path, servers: dict[str, dict], apply: bool, backup_root: Path) -> None:
    reject_symlinks(config_path)
    data = json.loads(config_path.read_text(encoding="utf-8")) if config_path.is_file() else {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {config_path}")
    mcp = data.setdefault("mcpServers", {})
    if not isinstance(mcp, dict):
        raise ValueError(f"Expected mcpServers object in {config_path}")
    added = [name for name in servers if name not in mcp]
    if not added:
        print(f"OK (MCP already present): {config_path}")
        return
    if not apply:
        print(f"DRY RUN MCP MERGE ({', '.join(added)}): {config_path}")
        return
    backup_file(config_path, backup_root)
    for name in added:
        mcp[name] = servers[name]
    atomic_write_text(config_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(f"UPDATED MCP ({', '.join(added)}): {config_path}")


def safe_extract_tar(tf: tarfile.TarFile, dest: Path) -> None:
    if sys.version_info >= (3, 12):
        tf.extractall(dest, filter="data")
        return
    dest_resolved = dest.resolve()
    for member in tf.getmembers():
        if member.issym() or member.islnk():
            raise RuntimeError(f"Unsafe link in tar archive: {member.name}")
        target = (dest / member.name).resolve()
        if dest_resolved not in target.parents and target != dest_resolved:
            raise RuntimeError(f"Unsafe path traversal in tar archive: {member.name}")
    tf.extractall(dest)


def install_craft_anything(entry: dict, apply: bool) -> None:
    bin_dir = Path.home() / ".local" / "bin"
    target = bin_dir / "craft-anything-cli"
    if target.is_file() and os.access(target, os.X_OK):
        print(f"OK (already installed): {target}")
        return
    system = platform.system().lower()
    machine = platform.machine().lower()
    assets = entry["assets"]
    if system == "darwin":
        asset = assets["macos_universal"]
    elif system == "linux" and machine in ("x86_64", "amd64"):
        asset = assets["linux_x86_64"]
    elif system == "linux" and machine in ("aarch64", "arm64"):
        asset = assets["linux_aarch64"]
    else:
        print(f"SKIP craft-anything: unsupported OS/arch ({system}/{machine}); see {entry['repo']}")
        return
    if not apply:
        print(f"DRY RUN DOWNLOAD: {asset['url']} -> {target} (verify SHA256)")
        return
    with tempfile.TemporaryDirectory(prefix="craft-anything-") as tmp:
        tmp_path = Path(tmp)
        archive = tmp_path / asset["filename"]
        urllib.request.urlretrieve(asset["url"], archive)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        expected = str(asset.get("sha256", "")).strip().lower()
        if len(expected) != 64 or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise RuntimeError(f"Missing or invalid pinned SHA256 for {asset['filename']}")
        if digest != expected:
            raise RuntimeError(f"SHA256 mismatch for {asset['filename']}: got {digest}, expected {expected}")
        if archive.suffix == ".zip":
            if system == "darwin" and shutil.which("ditto"):
                run_cmd(["ditto", "-x", "-k", str(archive), str(tmp_path / "out")], apply=True)
            else:
                with zipfile.ZipFile(archive) as zf:
                    zf.extractall(tmp_path / "out")
        else:
            with tarfile.open(archive) as tf:
                safe_extract_tar(tf, tmp_path / "out")
        found = next((p for p in (tmp_path / "out").rglob("craft-anything-cli") if p.is_file()), None)
        if not found:
            raise RuntimeError("craft-anything-cli binary not found in release archive")
        bin_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(found, target)
        target.chmod(0o755)
        if system == "darwin" and shutil.which("codesign"):
            run_cmd(["codesign", "--verify", "--strict", str(target)], apply=True)
        print(f"INSTALLED: {target}")


def merge_zaebal_codex_hook(codex_home: Path, apply: bool, backup_root: Path) -> None:
    hooks_path = codex_home / "hooks.json"
    reject_symlinks(hooks_path)
    data = json.loads(hooks_path.read_text(encoding="utf-8")) if hooks_path.is_file() else {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {hooks_path}")
    events = data.setdefault("hooks", {})
    groups = events.setdefault("UserPromptSubmit", [])
    already = any(
        isinstance(g, dict) and any(
            isinstance(h, dict) and "zaebal.py" in str(h.get("command", ""))
            for h in g.get("hooks", [])
        )
        for g in groups
    )
    if already:
        print(f"OK (Z.A.E.B.A.L. hook already present): {hooks_path}")
        return
    cmd = f"python3 {Path.home() / '.zaebal' / 'core' / 'zaebal.py'} --host codex"
    if not apply:
        print(f"DRY RUN HOOK MERGE (UserPromptSubmit -> zaebal.py): {hooks_path}")
        return
    backup_file(hooks_path, backup_root)
    groups.append({"hooks": [{"type": "command", "command": cmd, "timeout": 130}]})
    atomic_write_text(hooks_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(f"UPDATED HOOK (Z.A.E.B.A.L.): {hooks_path}")


def install_zaebal(entry: dict, tools_root: Path, codex_home: Path, claude_home: Path | None,
                   antigravity_home: Path | None, apply: bool, backup_root: Path) -> None:
    repo_dir = tools_root / "Z.A.E.B.A.L"
    if not repo_dir.is_dir():
        run_cmd(["git", "clone", entry["repo"] + ".git", str(repo_dir)], apply=apply)
    else:
        print(f"OK (already cloned): {repo_dir}")
    core_dst = Path.home() / ".zaebal" / "core"
    skill_targets = [codex_home / "skills" / "zaebal"]
    if claude_home:
        skill_targets.append(claude_home / "skills" / "zaebal")
    if antigravity_home:
        skill_targets.append(antigravity_home / "config/plugins/mrcertis-stack/skills/zaebal")
    if not apply:
        print(f"DRY RUN COPY: {repo_dir}/core -> {core_dst}")
        for dst in skill_targets:
            print(f"DRY RUN COPY: {repo_dir}/skills/zaebal -> {dst}")
        merge_zaebal_codex_hook(codex_home, apply=False, backup_root=backup_root)
        return
    if (repo_dir / "core").is_dir():
        core_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(repo_dir / "core", core_dst, dirs_exist_ok=True)
    if (repo_dir / "skills" / "zaebal").is_dir():
        for dst in skill_targets:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(repo_dir / "skills" / "zaebal", dst, dirs_exist_ok=True)
    merge_zaebal_codex_hook(codex_home, apply=True, backup_root=backup_root)
    print(f"INSTALLED Z.A.E.B.A.L. core, skills & Codex hook (review trust in /hooks; see docs/ZAEBAL.md)")


def install_plugin(entry: dict, *, codex_home: Path, claude_home: Path | None,
                   antigravity_home: Path | None, tools_root: Path, apply: bool,
                   backup_root: Path, with_crawl4ai_browser: bool = False) -> None:
    pid = entry["id"]
    print(f"\n--- [{pid}] {entry['name']} ---")

    if pid == "ponytail":
        if shutil.which("codex"):
            run_cmd(["codex", "plugin", "marketplace", "add", "DietrichGebert/ponytail", "--ref", entry["ref"]], apply=apply, allow_fail=True)
            run_cmd(["codex", "plugin", "add", "ponytail@ponytail"], apply=apply, allow_fail=True)
        if claude_home and shutil.which("claude"):
            print("NOTE (Claude Code): run `/plugin marketplace add DietrichGebert/ponytail` then `/plugin install ponytail@ponytail` inside Claude Code.")
        return

    if pid == "zaebal":
        install_zaebal(entry, tools_root, codex_home, claude_home, antigravity_home, apply, backup_root)
        return

    if pid == "rtk":
        if not shutil.which("rtk"):
            if platform.system().lower() == "darwin" and shutil.which("brew"):
                run_cmd(["brew", "install", "rtk"], apply=apply)
            else:
                print(f"MANUAL: install rtk binary first ({entry['repo']}), then re-run.")
                return
        if shutil.which("rtk") or not apply:
            run_cmd(["rtk", "init", "-g", "--codex"], apply=apply, allow_fail=True)
            if claude_home:
                run_cmd(["rtk", "init", "-g", "--agent", "claude", "--auto-patch", "--no-trust-filters"], apply=apply, allow_fail=True)
        return

    if pid == "graphify":
        if not shutil.which("uv"):
            print("SKIP graphify: `uv` not found. Install uv first, then run `uv tool install graphifyy`.")
            return
        if not shutil.which("graphify"):
            run_cmd(["uv", "tool", "install", "graphifyy"], apply=apply)
        run_cmd(["graphify", "install", "--platform", "codex"], apply=apply, allow_fail=True)
        if claude_home:
            run_cmd(["graphify", "install", "--platform", "claude"], apply=apply, allow_fail=True)
        if antigravity_home:
            run_cmd(["graphify", "install", "--platform", "antigravity"], apply=apply, allow_fail=True)
        return

    if pid == "choirboy-prompt":
        existing_home = Path.home() / "choirboy-prompt"
        target = tools_root / "choirboy-prompt"
        if existing_home.is_dir() or target.is_dir():
            print(f"OK (already present; on-demand only, no auto-hooks): {existing_home if existing_home.is_dir() else target}")
        else:
            run_cmd(["git", "clone", entry["repo"] + ".git", str(target)], apply=apply)
            print("NOTE: Choirboy Prompt is intentionally NOT wired via its install.sh (on-demand reading only).")
        return

    if pid == "crawl4ai":
        if not shutil.which("uv"):
            print("SKIP crawl4ai: `uv` not found. Install uv, then run `uv tool install --python '>=3.11' crawl4ai`.")
            return
        if not shutil.which("crwl"):
            run_cmd(["uv", "tool", "install", "--python", ">=3.11", "crawl4ai"], apply=apply)
        else:
            print("OK (already installed): crwl")
        if with_crawl4ai_browser:
            run_cmd(["crawl4ai-setup"], apply=apply, allow_fail=True)
        else:
            print("NOTE: run `crawl4ai-setup` manually if you want local headless Chromium (~300 MB).")
        return

    if pid in ("context7", "exa", "rea", "craft-anything"):
        if pid == "craft-anything":
            install_craft_anything(entry, apply)
        if pid == "rea":
            node_ver = detect_node_version()
            if node_ver and node_ver < (22, 19, 0):
                print(f"WARN: REA requires Node >= 22.19.0 (detected {node_ver[0]}.{node_ver[1]}.{node_ver[2]}).")
        claude_entries: dict[str, dict] = {}
        agy_entries: dict[str, dict] = {}
        if pid == "context7":
            if shutil.which("codex"):
                run_cmd(["codex", "mcp", "add", "context7", "--url", entry["mcp_url"]], apply=apply, allow_fail=True)
            claude_entries["context7"] = {"type": "http", "url": entry["mcp_url"]}
            agy_entries["context7"] = {"url": entry["mcp_url"]}
        elif pid == "exa":
            if shutil.which("codex"):
                run_cmd(["codex", "mcp", "add", "exa", "--url", entry["mcp_url"]], apply=apply, allow_fail=True)
                run_cmd(["codex", "mcp", "add", "tavily", "--url", entry["tavily_mcp_url"], "--bearer-token-env-var", "TAVILY_API_KEY"], apply=apply, allow_fail=True)
            claude_entries["exa"] = {"type": "http", "url": entry["mcp_url"], "headers": {"x-api-key": "${EXA_API_KEY}"}}
            claude_entries["tavily"] = {"type": "http", "url": entry["tavily_mcp_url"], "headers": {"Authorization": "Bearer ${TAVILY_API_KEY}"}}
            agy_entries["exa"] = {"url": entry["mcp_url"], "headers": {"x-api-key": "${EXA_API_KEY}"}}
            agy_entries["tavily"] = {"url": entry["tavily_mcp_url"], "headers": {"Authorization": "Bearer ${TAVILY_API_KEY}"}}
            print("NOTE: export EXA_API_KEY and TAVILY_API_KEY in your shell/host env (for Codex Exa header, see env_http_headers in global-config/mcp.example.toml).")
        elif pid == "rea":
            if shutil.which("codex"):
                run_cmd(["codex", "mcp", "add", "rea", "--", "npx", "-y", entry["npm_package"], "mcp"], apply=apply, allow_fail=True)
            claude_entries["rea"] = {"type": "stdio", "command": "npx", "args": ["-y", entry["npm_package"], "mcp"]}
            agy_entries["rea"] = {"command": "npx", "args": ["-y", entry["npm_package"], "mcp"]}
        elif pid == "craft-anything":
            if shutil.which("codex"):
                run_cmd(["codex", "mcp", "add", "craft-anything", "--", "craft-anything-cli", "mcp"], apply=apply, allow_fail=True)
            claude_entries["craft-anything"] = {"type": "stdio", "command": "craft-anything-cli", "args": ["mcp"]}
            agy_entries["craft-anything"] = {"command": "craft-anything-cli", "args": ["mcp"]}
        if claude_home:
            merge_json_mcp(Path.home() / ".claude.json", claude_entries, apply, backup_root)
        if antigravity_home:
            merge_json_mcp(antigravity_home / "config/mcp_config.json", agy_entries, apply, backup_root)
        return

    if pid == "mattpocock-skills":
        if not shutil.which("npx"):
            print("SKIP mattpocock-skills: `npx` not found.")
            return
        cmd = ["npx", "--yes", "skills@latest", "add", entry["repo"]]
        for sk in entry["skills"]:
            cmd.extend(["--skill", sk])
        cmd.extend(["--global", "--yes", "--copy"])
        run_cmd(cmd, apply=apply, allow_fail=True)
        return

    if pid == "gsd-core":
        if not shutil.which("npx"):
            print("SKIP gsd-core: `npx` not found.")
            return
        run_cmd(["npx", "--yes", entry["npm_package"], "--codex", "--global"], apply=apply, allow_fail=True)
        if claude_home:
            run_cmd(["npx", "--yes", entry["npm_package"], "--claude", "--global"], apply=apply, allow_fail=True)
        return

    if pid == "refero":
        if shutil.which("codex"):
            run_cmd(["codex", "plugin", "marketplace", "add", "referodesign/refero_skill"], apply=apply, allow_fail=True)
            run_cmd(["codex", "plugin", "add", "refero@refero"], apply=apply, allow_fail=True)
        if claude_home:
            print("NOTE (Claude Code): run `/plugin marketplace add referodesign/refero_skill` then `/plugin install refero@refero`.")
        return

    if pid == "sl-ui-library":
        print(f"RECOMMENDED UI LIBRARY: follow project setup at {entry['repo']} (requires Node >= 22).")
        return


def select_entries(manifest: dict, with_optional: bool, only: set[str], skip: set[str]) -> list[dict]:
    pool = list(manifest.get("core", []))
    if with_optional or only:
        pool.extend(manifest.get("optional", []))
    all_ids = {e["id"] for e in pool}
    unknown = only - all_ids
    if unknown:
        raise ValueError(f"Unknown plugin id(s): {', '.join(sorted(unknown))}")
    if only:
        return [e for e in pool if e["id"] in only and e["id"] not in skip]
    base = list(manifest.get("core", [])) + (list(manifest.get("optional", [])) if with_optional else [])
    return [e for e in base if e["id"] not in skip]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", "~/.codex")))
    parser.add_argument("--claude-home", type=Path, default=None)
    parser.add_argument("--antigravity-home", type=Path, default=None)
    parser.add_argument("--tools-root", type=Path, default=Path("~/tools"))
    parser.add_argument("--with-optional", action="store_true", help="also install optional/recommended entries (gsd-core, refero, sl-ui-library)")
    parser.add_argument("--with-crawl4ai-browser", action="store_true", help="also run crawl4ai-setup to download local Chromium")
    parser.add_argument("--only", default="", help="comma-separated plugin IDs to install")
    parser.add_argument("--skip", default="", help="comma-separated plugin IDs to skip")
    parser.add_argument("--apply", action="store_true", help="execute installation commands (default: dry-run)")
    args = parser.parse_args(argv)

    manifest = load_manifest()
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    try:
        entries = select_entries(manifest, args.with_optional, only, skip)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    codex_home = args.codex_home.expanduser().absolute()
    claude_home = args.claude_home.expanduser().absolute() if args.claude_home else None
    agy_home = args.antigravity_home.expanduser().absolute() if args.antigravity_home else None
    tools_root = args.tools_root.expanduser().absolute()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    backup_root = codex_home / "stack-backups" / f"plugins-{stamp}"

    print(f"Mode: {'APPLY' if args.apply else 'DRY RUN'} | Entries: {', '.join(e['id'] for e in entries)}")
    for entry in entries:
        install_plugin(
            entry,
            codex_home=codex_home,
            claude_home=claude_home,
            antigravity_home=agy_home,
            tools_root=tools_root,
            apply=args.apply,
            backup_root=backup_root,
            with_crawl4ai_browser=args.with_crawl4ai_browser,
        )
    if not args.apply:
        print("\nDry run complete. Re-run with --apply to install.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
