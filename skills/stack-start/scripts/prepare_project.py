#!/usr/bin/env python3
"""Idempotently scaffold a lean MrCertis Stack skeleton inside a new project."""

from __future__ import annotations

import argparse
from pathlib import Path

AGENTS_TEMPLATE = """# Project Rules

Keep this file to active project rules only (no dated changelog).

## Commands
- Gate check: `./gate`
"""

CURRENT_WORK_TEMPLATE = """# Current Work

Keep this file under 250 lines (archive older completed phases to `docs/journal/`).

## Active Goal
- Define initial requirements and verify `./gate`.
"""

GATE_TEMPLATE = """#!/usr/bin/env bash
set -euo pipefail

# Single fast project gate (exit 0/1, <= 2 KB tail on failure).
echo "PASS: baseline gate ready (replace with real test/build commands)"
"""

GITIGNORE_ADDITIONS = (
    ".claude/worktrees/",
    "__pycache__/",
    ".DS_Store",
)


def prepare(project: Path) -> list[Path]:
    project = project.expanduser().resolve(strict=True)
    if not project.is_dir() or project == Path.home() or project == Path(project.anchor):
        raise ValueError("Choose the actual project directory")
    if (project / "scripts/install_config.py").exists() and (project / "global-config/AGENTS.md").exists():
        raise ValueError("Choose the new project, not the mrcertis-stack distribution")

    created: list[Path] = []
    files = (
        (project / "AGENTS.md", AGENTS_TEMPLATE, False),
        (project / "CURRENT-WORK.md", CURRENT_WORK_TEMPLATE, False),
        (project / "gate", GATE_TEMPLATE, True),
    )
    for target, content, executable in files:
        if target.is_symlink():
            raise ValueError(f"Project file symlink needs review: {target}")
        if not target.exists():
            target.write_text(content, encoding="utf-8")
            if executable:
                target.chmod(0o755)
            created.append(target)

    gitignore = project / ".gitignore"
    if gitignore.is_symlink():
        raise ValueError(f"Project file symlink needs review: {gitignore}")
    existing = gitignore.read_text(encoding="utf-8").splitlines() if gitignore.is_file() else []
    missing = [line for line in GITIGNORE_ADDITIONS if line not in existing]
    if missing:
        prefix = ("\n".join(existing) + "\n") if existing else ""
        gitignore.write_text(prefix + "\n".join(missing) + "\n", encoding="utf-8")
        created.append(gitignore)

    print(f"Project skeleton ready: {project}")
    print("Next: clarify requirements (grill-with-docs if deep), plan on flagship model, and wire tests into ./gate.")
    return created


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    args = parser.parse_args()
    try:
        prepare(args.project)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Project preparation stopped: {exc}\n")
