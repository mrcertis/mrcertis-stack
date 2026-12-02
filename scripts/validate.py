#!/usr/bin/env python3
"""Validate the public mrcertis-stack distribution without reading user configs."""

from pathlib import Path
import re
import sys
from urllib.parse import unquote

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "README.md",
    "README.en.md",
    "AGENTS.md",
    "plugins.md",
    "plugins.en.md",
    "NOTICE.md",
    "LICENSE",
    "CHANGELOG.md",
    ".gitignore",
    "global-config/AGENTS.md",
    "global-config/CLAUDE.md",
    "global-config/PROJECTS.example.md",
    "global-config/mcp.example.toml",
    "global-config/claude-agents/planner.md",
    "global-config/claude-agents/implementer.md",
    "global-config/claude-agents/scout.md",
    "global-config/claude-agents/reviewer.md",
    "global-config/codex-agents/planner.toml",
    "global-config/codex-agents/implementer.toml",
    "global-config/codex-agents/scout.toml",
    "global-config/codex-agents/reviewer.toml",
    "antigravity/plugin.json",
    "antigravity/hooks.json",
    "antigravity/hooks-adapter.py",
    "antigravity/sync-from-codex.py",
    "antigravity/scripts/agy-usage-report.py",
    "antigravity/rules/99-host-antigravity.md",
    "hooks/stack-context.py",
    "scripts/install_config.py",
    "scripts/validate.py",
    "skills/carbon-architect/SKILL.md",
    "skills/stack-start/SKILL.md",
    "skills/stack-start/scripts/prepare_project.py",
    "tests/test_install.py",
    "docs/EXPLAINER.md",
    "docs/EXPLAINER.en.md",
    "docs/AGENT-SETUP.md",
    "docs/AGENT-SETUP.ru.md",
    "docs/INSTALL.md",
    "docs/USAGE.md",
    "docs/VERIFY.md",
    "docs/NEW-PROJECT.md",
    "docs/HOOKS.md",
    "docs/ZAEBAL.md",
    "docs/SECURITY-CHECK.md",
    "docs/AFTER-INSTALL.md",
    "docs/UPGRADE.md",
}

errors = []
for name in sorted(EXPECTED):
    path = ROOT / name
    if not path.is_file():
        errors.append(f"Missing: {name}")
        continue
    content = path.read_text(encoding="utf-8")
    if name.endswith(".md"):
        for target in re.findall(r"\]\(([^)]+)\)", content):
            if target.startswith(("https://", "http://", "#", "mailto:", "file://", "conversation://")):
                continue
            relative = unquote(target.split("#", 1)[0]).strip()
            if relative and not (path.parent / relative).exists():
                errors.append(f"Broken local link in {name}: {target}")
    if name.endswith(".toml") and tomllib is not None:
        try:
            tomllib.loads(content)
        except Exception as exc:
            errors.append(f"Invalid TOML in {name}: {exc}")
    if name != "scripts/validate.py":
        for pattern in (
            r"/Users/[^/\s<>]+/",
            r"gh[pousr]_[A-Za-z0-9]{20,}",
            r"ctx7sk-[A-Za-z0-9_-]{12,}",
            r"sk-[A-Za-z0-9_-]{24,}",
            r"-----BEGIN .*PRIVATE KEY-----",
        ):
            if re.search(pattern, content):
                errors.append(f"Possible private data in {name}: matched {pattern}")

for path in ROOT.rglob("*"):
    rel_parts = path.relative_to(ROOT).parts
    if ".git" in rel_parts or "__pycache__" in rel_parts:
        continue
    if path.is_symlink():
        errors.append(f"Unexpected symlink: {path.relative_to(ROOT)}")
    elif path.is_file() and path.relative_to(ROOT).as_posix() not in EXPECTED:
        errors.append(f"Unreviewed publication file: {path.relative_to(ROOT)}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"PASS: {len(EXPECTED)} public files; local links, TOML and disclosure checks")
