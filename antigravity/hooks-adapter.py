#!/usr/bin/env python3
"""Bridge Codex Stack / Ponytail / Z.A.E.B.A.L. hooks into Antigravity hooks.json."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any

CODEX_HOOKS_DIR = Path.home() / ".codex" / "hooks"
STACK_HOOK_SCRIPT = CODEX_HOOKS_DIR / "mrcertis-stack" / "stack-context.py"
LEGACY_HOOK_SCRIPT = CODEX_HOOKS_DIR / "codex-stack" / "stack-context.py"
PONYTAIL_CACHE_DIRS = (
    Path.home() / ".codex" / "plugins" / "cache" / "ponytail" / "ponytail",
    Path.home() / ".claude" / "plugins" / "cache" / "ponytail" / "ponytail",
)
ZAEBAL_SCRIPT = Path.home() / ".zaebal" / "core" / "zaebal.py"
ZAEBAL_AGY_STATE_DIR = Path.home() / ".zaebal-agy"
STATE_DIR = Path(__file__).resolve().parent / ".hook-state"
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def extract_context_from_output(stdout: str) -> str:
    raw = stdout.strip()
    if not raw:
        return ""
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return raw
    if isinstance(parsed, dict):
        specific = parsed.get("hookSpecificOutput")
        if isinstance(specific, dict):
            ctx = specific.get("additionalContext")
            if isinstance(ctx, str) and ctx.strip():
                return ctx.strip()
        sys_msg = parsed.get("systemMessage")
        if isinstance(sys_msg, str) and sys_msg.strip():
            return sys_msg.strip()
    return ""


def run_python_hook(script_path: Path, payload: dict[str, Any], timeout: int = 8) -> str:
    if not script_path.is_file():
        return ""
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            input=json.dumps(payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return extract_context_from_output(proc.stdout) if proc.returncode == 0 else ""


def resolve_ponytail_root(cache_dirs: tuple[Path, ...] = PONYTAIL_CACHE_DIRS) -> Path | None:
    candidates: list[tuple[tuple[int, int, int], Path]] = []
    for cache_dir in cache_dirs:
        try:
            if not cache_dir.is_dir():
                continue
            for entry in cache_dir.iterdir():
                m = SEMVER_RE.match(entry.name) if entry.is_dir() else None
                if m and (entry / "hooks" / "ponytail-activate.js").is_file():
                    candidates.append(((int(m.group(1)), int(m.group(2)), int(m.group(3))), entry))
        except OSError:
            continue
    candidates.sort(key=lambda item: item[0])
    return candidates[-1][1] if candidates else None


def run_ponytail_hook(script_name: str, payload: dict[str, Any], cwd: str = "", timeout: int = 8) -> str:
    root = resolve_ponytail_root()
    if root is None:
        return ""
    script_path = root / "hooks" / script_name
    node_bin = shutil.which("node") or "/opt/homebrew/bin/node"
    if not script_path.is_file() or not Path(node_bin).is_file():
        return ""
    env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(root), "CODEX_HOME": str(Path.home() / ".codex")}
    run_cwd = cwd if cwd and Path(cwd).is_dir() else None
    try:
        proc = subprocess.run(
            [node_bin, str(script_path)],
            input=json.dumps(payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
            cwd=run_cwd,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return extract_context_from_output(proc.stdout) if proc.returncode == 0 else ""


def run_zaebal_hook(payload: dict[str, Any], timeout: int = 130) -> str:
    if os.environ.get("ZAEBAL_INTERNAL") or not ZAEBAL_SCRIPT.is_file():
        return ""
    env = {**os.environ, "ZAEBAL_STATE_DIR": str(os.environ.get("ZAEBAL_STATE_DIR") or ZAEBAL_AGY_STATE_DIR)}
    try:
        proc = subprocess.run(
            [sys.executable, str(ZAEBAL_SCRIPT), "--host", "antigravity"],
            input=json.dumps(payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return extract_context_from_output(proc.stdout) if proc.returncode == 0 else ""


def is_new_user_prompt(conversation_id: str, last_user_input: str, state_dir: Path = STATE_DIR, suffix: str = "last_prompt") -> bool:
    if not last_user_input:
        return False
    state_dir.mkdir(parents=True, exist_ok=True)
    conv_hash = hashlib.sha256(conversation_id.encode("utf-8")).hexdigest()[:24]
    prompt_hash = hashlib.sha256(last_user_input.encode("utf-8")).hexdigest()
    marker = state_dir / f"{conv_hash}.{suffix}"
    try:
        if marker.is_file() and marker.read_text(encoding="utf-8").strip() == prompt_hash:
            return False
        marker.write_text(prompt_hash, encoding="utf-8")
    except OSError:
        return True
    return True


def build_response(messages: list[str]) -> dict[str, Any]:
    cleaned = [m.strip() for m in messages if m and m.strip()]
    if not cleaned:
        return {}
    return {"injectSteps": [{"systemMessage": {"systemMessage": "\n\n".join(cleaned)}}]}


def handle_event(mode: str, agy_input: dict[str, Any], state_dir: Path = STATE_DIR) -> dict[str, Any]:
    cwd = agy_input.get("cwd") or ""
    if not cwd and isinstance(agy_input.get("workspacePaths"), list) and agy_input["workspacePaths"]:
        cwd = str(agy_input["workspacePaths"][0])
    conversation_id = str(agy_input.get("conversationId") or "unknown")
    last_user_input = str(agy_input.get("lastUserInput") or "")
    codex_payload = {
        "cwd": cwd,
        "session_id": conversation_id,
        "hook_event_name": "SessionStart" if mode == "session-start" else "UserPromptSubmit",
    }
    stack_script = STACK_HOOK_SCRIPT if STACK_HOOK_SCRIPT.is_file() else LEGACY_HOOK_SCRIPT
    messages: list[str] = []
    if mode == "session-start":
        messages.append(run_python_hook(stack_script, codex_payload))
        messages.append(run_ponytail_hook("ponytail-activate.js", codex_payload, cwd=cwd))
    elif mode == "pre-invocation":
        if not is_new_user_prompt(conversation_id, last_user_input, state_dir=state_dir):
            return {}
        messages.append(run_python_hook(stack_script, codex_payload))
        messages.append(run_ponytail_hook("ponytail-mode-tracker.js", {**codex_payload, "prompt": last_user_input}, cwd=cwd))
    elif mode == "zaebal":
        if os.environ.get("ZAEBAL_INTERNAL") or not is_new_user_prompt(conversation_id, last_user_input, state_dir=state_dir, suffix="last_zaebal"):
            return {}
        zaebal_payload: dict[str, Any] = {"session_id": conversation_id, "cwd": cwd, "prompt": last_user_input}
        if isinstance(agy_input.get("transcriptPath"), str) and agy_input["transcriptPath"]:
            zaebal_payload["transcript_path"] = agy_input["transcriptPath"]
        messages.append(run_zaebal_hook(zaebal_payload))
    return build_response(messages)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "session-start"
    try:
        raw = sys.stdin.read()
        agy_input = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        agy_input = {}
    out = handle_event(mode, agy_input if isinstance(agy_input, dict) else {})
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
