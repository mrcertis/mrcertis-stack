#!/usr/bin/env python3
"""Sync ~/.codex/AGENTS.md into Antigravity rule chunks (<24 KB each)."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

DEFAULT_SOURCE = Path.home() / ".codex" / "AGENTS.md"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "rules"
HARD_LIMIT_BYTES = 24_000
SAFE_LIMIT_BYTES = 22_000
FRONTMATTER = "---\ntrigger: always_on\n---\n\n"


def split_markdown_sections(text: str) -> list[str]:
    lines = text.splitlines(keepends=True)
    sections: list[str] = []
    current: list[str] = []
    for line in lines:
        if line.startswith("# ") and current:
            sections.append("".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        sections.append("".join(current))
    return sections


def split_oversized_section(section: str, max_body_bytes: int) -> list[str]:
    if len(section.encode("utf-8")) <= max_body_bytes:
        return [section]
    chunks: list[str] = []
    current: list[str] = []
    current_bytes = 0
    for line in section.splitlines(keepends=True):
        line_bytes = len(line.encode("utf-8"))
        if current and current_bytes + line_bytes > max_body_bytes:
            chunks.append("".join(current))
            current = [line]
            current_bytes = line_bytes
        else:
            current.append(line)
            current_bytes += line_bytes
    if current:
        chunks.append("".join(current))
    return chunks


def pack_sections(sections: list[str], safe_limit: int = SAFE_LIMIT_BYTES) -> list[str]:
    header_reserve = len((FRONTMATTER + "<!-- Auto-synced part 99/99 -->\n\n").encode("utf-8"))
    max_body_bytes = safe_limit - header_reserve
    normalized: list[str] = []
    for sec in sections:
        normalized.extend(split_oversized_section(sec, max_body_bytes))
    chunks: list[str] = []
    current: list[str] = []
    current_bytes = 0
    for sec in normalized:
        sec_bytes = len(sec.encode("utf-8"))
        if current and current_bytes + sec_bytes > max_body_bytes:
            chunks.append("".join(current).rstrip() + "\n")
            current = [sec]
            current_bytes = sec_bytes
        else:
            current.append(sec)
            current_bytes += sec_bytes
    if current:
        chunks.append("".join(current).rstrip() + "\n")
    return chunks


def sync_agents_md(source: Path = DEFAULT_SOURCE, out_dir: Path = DEFAULT_OUT_DIR) -> list[tuple[Path, int]]:
    if not source.is_file():
        raise FileNotFoundError(f"Source file not found: {source}")
    raw = source.read_text(encoding="utf-8")
    chunks = pack_sections(split_markdown_sections(raw))
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("[0-8][0-9]-agents.md"):
        old.unlink()
    written: list[tuple[Path, int]] = []
    total = len(chunks)
    for idx, body in enumerate(chunks, start=1):
        filename = f"{idx:02d}-agents.md"
        content = f"{FRONTMATTER}<!-- Auto-synced from ~/.codex/AGENTS.md (part {idx}/{total}). Do not edit manually; run sync-from-codex.py -->\n\n{body}"
        size = len(content.encode("utf-8"))
        if size > HARD_LIMIT_BYTES:
            raise ValueError(f"{filename} exceeded {HARD_LIMIT_BYTES} bytes: {size}")
        target = out_dir / filename
        target.write_text(content, encoding="utf-8")
        written.append((target, size))
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    for path, size in sync_agents_md(args.source, args.out_dir):
        print(f"OK: {path.name} — {size} bytes (limit {HARD_LIMIT_BYTES})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
