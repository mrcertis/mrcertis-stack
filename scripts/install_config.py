#!/usr/bin/env python3
"""Install MrCertis Stack across Codex, Claude Code, and Antigravity (dry-run by default)."""

from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ("SessionStart", "UserPromptSubmit", "PostCompact")
ROLE_NAMES = ("planner", "implementer", "scout", "reviewer")
RULE_FILES = ("delegation.md", "host-codex.md", "workflows.md", "wiki-and-gsd-reference.md")
DEFAULT_AGY_MODEL = "Gemini 4 Neon (Medium)"


def check_path(path: Path) -> None:
    for candidate in (path, *path.parents):
        if candidate.is_symlink():
            raise ValueError(f"Symlink requires manual review: {candidate}")
    if path.exists() and not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")


def merge_hooks(data, command: str):
    if not isinstance(data, dict) or not isinstance(data.get("hooks", {}), dict):
        raise ValueError("hooks.json must contain an object of events")
    result = copy.deepcopy(data)
    events = result.setdefault("hooks", {})
    for event, groups in events.items():
        if not isinstance(groups, list):
            raise ValueError(f"Invalid event list: {event}")
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                raise ValueError(f"Invalid hook group: {event}")
            if any(not isinstance(hook, dict) for hook in group["hooks"]):
                raise ValueError(f"Invalid handler: {event}")
    for event in EVENTS:
        groups = events.setdefault(event, [])
        groups[:] = [
            g for g in groups
            if g != {"hooks": [{"type": "command", "command": command, "timeout": 10}]}
            and not any(
                isinstance(h, dict) and str(h.get("command", "")).endswith("hooks/codex-stack/stack-context.py")
                for h in g.get("hooks", [])
            )
        ]
        groups.append({"hooks": [{"type": "command", "command": command, "timeout": 10}]})
    return result


def atomic_write(path: Path, content: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".mrcertis-stack-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
        if executable:
            os.chmod(temporary, 0o755)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def render_codex_template(path: Path, codex_home: Path, tools_root: Path) -> str:
    content = path.read_text(encoding="utf-8")
    return content.replace("<TOOLS_ROOT>", str(tools_root)).replace("~/.codex", str(codex_home))


def claude_include(codex_home: Path) -> str:
    default = Path.home() / ".codex"
    return "@~/.codex/AGENTS.md" if codex_home == default else f"@{codex_home}/AGENTS.md"


def load_sync_module(sync_script: Path):
    spec = importlib.util.spec_from_file_location("sync_from_codex", sync_script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def install(codex_home: Path, tools_root: Path, apply: bool = False,
            claude_home: Path | None = None, antigravity_home: Path | None = None,
            agy_default_model: str = DEFAULT_AGY_MODEL) -> None:
    if (codex_home / "AGENTS.override.md").exists():
        raise ValueError("AGENTS.override.md shadows AGENTS.md; review and archive it explicitly first")
    rules_dir = codex_home / "rules"
    if rules_dir.is_symlink() or (rules_dir.exists() and not rules_dir.is_dir()):
        raise ValueError(f"Expected a directory or absent path: {rules_dir}")

    pairs: list[tuple[Path, str, bool]] = []

    # 1. Codex core + modular rules + hooks + stack-start + thin role agents
    hooks_path = codex_home / "hooks.json"
    check_path(hooks_path)
    hook_script_target = codex_home / "hooks/mrcertis-stack/stack-context.py"
    data = json.loads(hooks_path.read_text(encoding="utf-8")) if hooks_path.exists() else {}
    command = f"{shlex.quote(sys.executable)} {shlex.quote(str(hook_script_target))}"
    merged_hooks = merge_hooks(data, command)

    agents_target = codex_home / "AGENTS.md"
    check_path(agents_target)
    template = render_codex_template(ROOT / "global-config/AGENTS.md", codex_home, tools_root)

    skill_md = (ROOT / "skills/stack-start/SKILL.md").read_text(encoding="utf-8")
    prep_py = (ROOT / "skills/stack-start/scripts/prepare_project.py").read_text(encoding="utf-8")
    researcher_md = (ROOT / "skills/researcher/SKILL.md").read_text(encoding="utf-8")

    pairs.extend([
        (agents_target, template, False),
        (hooks_path, json.dumps(merged_hooks, ensure_ascii=False, indent=2) + "\n", False),
        (hook_script_target, (ROOT / "hooks/stack-context.py").read_text(encoding="utf-8"), True),
        (codex_home / "skills/stack-start/SKILL.md", skill_md, False),
        (codex_home / "skills/stack-start/scripts/prepare_project.py", prep_py, True),
        (codex_home / "skills/researcher/SKILL.md", researcher_md, False),
    ])
    for rule_name in RULE_FILES:
        pairs.append((
            rules_dir / rule_name,
            render_codex_template(ROOT / "global-config/rules" / rule_name, codex_home, tools_root),
            False,
        ))
    for role in ROLE_NAMES:
        pairs.append((
            codex_home / f"agents/{role}.toml",
            (ROOT / f"global-config/codex-agents/{role}.toml").read_text(encoding="utf-8"),
            False,
        ))

    # 2. Claude Code adapter + thin role agents
    if claude_home:
        claude_md_target = claude_home / "CLAUDE.md"
        check_path(claude_md_target)
        default_codex = Path.home() / ".codex"
        line = claude_include(codex_home)
        if claude_md_target.exists():
            claude_md = claude_md_target.read_text(encoding="utf-8")
            if line not in claude_md.splitlines():
                claude_md = (claude_md.rstrip("\n") + "\n\n" if claude_md.strip() else "") + line + "\n"
        else:
            claude_md = (ROOT / "global-config/CLAUDE.md").read_text(encoding="utf-8").replace("@~/.codex/AGENTS.md", line)
            if codex_home != default_codex:
                claude_md = claude_md.replace("~/.codex", str(codex_home))
        pairs.extend([
            (claude_md_target, claude_md, False),
            (claude_home / "skills/stack-start/SKILL.md", skill_md, False),
            (claude_home / "skills/stack-start/scripts/prepare_project.py", prep_py, True),
            (claude_home / "skills/researcher/SKILL.md", researcher_md, False),
        ])
        for role in ROLE_NAMES:
            pairs.append((
                claude_home / f"agents/{role}.md",
                (ROOT / f"global-config/claude-agents/{role}.md").read_text(encoding="utf-8"),
                False,
            ))

    # 3. Antigravity plugin + carbon-architect skill + usage reporter + CLI default model
    agy_plugin_dir: Path | None = None
    if antigravity_home:
        agy_plugin_dir = antigravity_home / "config/plugins/mrcertis-stack"
        agy_settings_path = antigravity_home / "antigravity-cli/settings.json"
        check_path(agy_settings_path)
        agy_settings = json.loads(agy_settings_path.read_text(encoding="utf-8")) if agy_settings_path.exists() else {}
        if not isinstance(agy_settings, dict):
            raise ValueError("Antigravity settings.json must contain a JSON object")
        agy_settings["model"] = agy_default_model
        pairs.extend([
            (agy_settings_path, json.dumps(agy_settings, ensure_ascii=False, indent=2) + "\n", False),
            (agy_plugin_dir / "plugin.json", (ROOT / "antigravity/plugin.json").read_text(encoding="utf-8"), False),
            (agy_plugin_dir / "hooks.json", (ROOT / "antigravity/hooks.json").read_text(encoding="utf-8"), False),
            (agy_plugin_dir / "hooks-adapter.py", (ROOT / "antigravity/hooks-adapter.py").read_text(encoding="utf-8"), True),
            (agy_plugin_dir / "sync-from-codex.py", (ROOT / "antigravity/sync-from-codex.py").read_text(encoding="utf-8"), True),
            (agy_plugin_dir / "scripts/agy-usage-report.py", (ROOT / "antigravity/scripts/agy-usage-report.py").read_text(encoding="utf-8"), True),
            (agy_plugin_dir / "rules/99-host-antigravity.md", (ROOT / "antigravity/rules/99-host-antigravity.md").read_text(encoding="utf-8"), False),
            (agy_plugin_dir / "skills/carbon-architect/SKILL.md", (ROOT / "skills/carbon-architect/SKILL.md").read_text(encoding="utf-8"), False),
            (agy_plugin_dir / "skills/stack-start/SKILL.md", skill_md, False),
            (agy_plugin_dir / "skills/stack-start/scripts/prepare_project.py", prep_py, True),
            (agy_plugin_dir / "skills/researcher/SKILL.md", researcher_md, False),
        ])

    for path, _, _ in pairs:
        check_path(path)

    changes = [
        (path, content, exe)
        for path, content, exe in pairs
        if not path.exists() or path.read_text(encoding="utf-8") != content
    ]
    for path, _, _ in changes:
        print(f"{'INSTALL' if apply else 'DRY RUN'}: {path}")
    if not apply:
        return
    if codex_home == ROOT or ROOT in codex_home.parents:
        raise ValueError("CODEX_HOME must be outside the public checkout")

    if changes:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        backup = codex_home / "stack-backups" / stamp
        check_path(backup / "manifest.json")
        backup.mkdir(parents=True, mode=0o700)
        manifest = []
        for index, (path, _, _) in enumerate(changes):
            prior = path.exists()
            name = f"{index}-{path.name}"
            if prior:
                shutil.copyfile(path, backup / name)
                (backup / name).chmod(0o600)
            manifest.append({"target": str(path), "existed": prior, "backup": name if prior else None})
        atomic_write(backup / "manifest.json", json.dumps(manifest, indent=2) + "\n")
        for path, content, exe in changes:
            atomic_write(path, content, executable=exe)
        print(f"Backup: {backup}")

    if agy_plugin_dir is not None:
        sync_mod = load_sync_module(ROOT / "antigravity/sync-from-codex.py")
        sync_mod.sync_agents_md(agents_target, agy_plugin_dir / "rules")
        print(f"Synced Antigravity rule chunks into {agy_plugin_dir / 'rules'}")

    print("Installed files cleanly. Review and trust hooks in your host UI, then start a new session.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", "~/.codex")))
    parser.add_argument("--tools-root", type=Path, default=Path("~/tools"))
    parser.add_argument("--claude-home", type=Path, help="also install Claude Code adapter and thin role agents (e.g. ~/.claude)")
    parser.add_argument("--antigravity-home", type=Path, help="also install Antigravity plugin, carbon-architect skill, and usage reporter (e.g. ~/.gemini)")
    parser.add_argument("--agy-default-model", default=DEFAULT_AGY_MODEL, help=f"default Antigravity CLI model written to antigravity-cli/settings.json (default: {DEFAULT_AGY_MODEL})")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    codex_home = args.codex_home.expanduser().absolute()
    tools_root = args.tools_root.expanduser().absolute()
    claude_home = args.claude_home.expanduser().absolute() if args.claude_home else None
    agy_home = args.antigravity_home.expanduser().absolute() if args.antigravity_home else None
    try:
        install(codex_home, tools_root, apply=args.apply, claude_home=claude_home, antigravity_home=agy_home,
                agy_default_model=args.agy_default_model)
    except (ValueError, OSError) as exc:
        print(f"Installation stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
