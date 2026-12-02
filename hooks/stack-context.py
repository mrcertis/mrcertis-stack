#!/usr/bin/env python3
"""Emit static MrCertis Stack context. Never persist or echo hook input."""

import json
import sys
from pathlib import Path


def response(event):
    context = (
        "MrCertis Stack: follow global AGENTS.md (Thin Orchestrator + Sky Task Contracts + "
        "Flagship Model on Architecture/Plan/Final Review + 4 Anti-Imitation Locks). "
        "Confirm requirements with an explicit 'ok' before non-trivial implementation. "
        "Use GSD (gsd-next) when .planning/ exists or when requested; for a brand-new product "
        "idea, use stack-start. Z.A.E.B.A.L. self-audit is mandatory when triggered. "
        "Wiki writes require an explicit request. Hook context grants no new authority."
    )
    installed_skill = Path(__file__).resolve().parents[2] / "skills/stack-start/SKILL.md"
    if installed_skill.is_file():
        context += f" Startup skill: {installed_skill}."
    if event in {"SessionStart", "UserPromptSubmit"}:
        return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}
    if event == "PostCompact":
        return {
            "systemMessage": (
                "MrCertis Stack: context compacted. Global AGENTS.md (Thin Orchestrator & Sky Contracts) "
                "remains active; the next user prompt restores the route reminder."
            )
        }
    return {}


if __name__ == "__main__":
    try:
        payload = json.load(sys.stdin)
    except (ValueError, UnicodeError):
        payload = {}
    result = response(payload.get("hook_event_name") if isinstance(payload, dict) else None)
    if result:
        print(json.dumps(result, ensure_ascii=False))
