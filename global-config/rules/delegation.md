# Delegation and verification

Before delegating, read only the active host's ladder listed in `~/.codex/AGENTS.md` (`~/.codex/rules/host-codex.md` in Codex, `~/.claude/CLAUDE.md` in Claude Code, `~/.gemini/config/plugins/mrcertis-stack/rules/99-host-antigravity.md` in Antigravity). Apply the host's flagship tiers to architecture, decomposition, plan review, and final fresh-context review of non-trivial changes. Apply its workhorse to bounded implementation and its fast/light tier to broad scouting and mechanical triage.

## Thin Orchestrator

Keep the main session lean. Hold user dialogue, task state, and acceptance. Keep raw dumps, multi-KB logs, and 100+ exploration steps out of Main. Answer directly in Main when answerable from context or 1–3 targeted reads/commands on known files. Spawn read-only scouts only for wide search (>3–4 files or unknown locations), returning file paths and a digest of ≤15 lines. On "find all" / inventory searches, if output is paginated or truncated, the scout must page to the end or explicitly report `INCOMPLETE`. Wrap multi-step checks into a single `gate`/`check` script or command that writes full logs to disk and prints a ≤2 KB error tail and the exit code.

## Sky Task Contract & Economical Loop

When delegating work (1 independent plan task = 1 fresh worker, parallel writers in separate worktrees), pass a compact 20–30 line contract instead of session history:

1. `Goal` (1–2 sentences) & `Known Facts` (5–10 lines already verified).
2. `Allowed Reads` (*permission, not a reading list* — grep first, read line ranges for files >12 KB).
3. `Write Scope` (exact files allowed to modify).
4. `Numbered Checks` (`C1..Cn` exact commands). Preflight check executables in the active runtime (`command -v` / venv path) before spawning a worker (do NOT run full test suites twice). At least one `C1..Cn` must be a semantic check of requested behavior or value (never bare "file exists / exit 0"). Verify multi-step numerical outputs by deterministic calculation, script, or SQL rather than mental math.
5. `Stop Rule`. Worker reply starts on line 1 with `DONE`, `BLOCKED`, or `NEEDS_CONTEXT`. Recover in-turn from technical stale-read/format errors inside `Write Scope`. If genuinely ambiguous, blocked, or needing files outside `Write Scope`, stop and return a 1-line question. Never guess. Include Core safety (`trash` on macOS / direct delete of own temp & closed worktrees on remote Linux servers, no secrets, no paid/external actions without "ok").

Batch independent reads and SSH slices in one turn.

## Anti-Imitation Locks (Core)

Never fake green checks or required pipelines (e.g., parser candidate builds, signed generators, migrations).

1. *Locked yardstick:* Existing tests, gate scripts (`gate`/`verify`), and project rules stay outside the worker's `Write Scope` unless explicitly requested. Fix your code. Never weaken or skip tests.
2. *No bypass scripts on tool failure:* If a required pipeline, skill, API, or builder fails, STOP immediately and report in 1 line. Writing ad-hoc scripts, stubs, `except: pass`, or hand-crafted output JSON/HTML to mimic the pipeline is strictly forbidden.
3. *Independent gate & provenance:* After a worker finishes, the orchestrator runs `git diff --name-only` (against `Write Scope`) and `C1..Cn` itself, and verifies physical artifacts on disk (`run_id` folders, timestamps, output `sha256` receipts) wherever an external pipeline was required. Lost exit code or raw capture overflow without a saved disk log fails a check. Intentional `gate`/`rtk` `<=2 KB` stdout tails with full log saved on disk are valid.
4. *Adversarial final review:* For any non-trivial feature, bugfix, or pipeline run, once mechanical gates pass (`exit 0`), a fresh read-only flagship reviewer checks the diff and disk receipts specifically for imitation, bypassed instructions, stubs, and regressions. **Skip** re-review (`r2`) after targeted fixes verifiable by tests/diff in Main, and **skip** 2nd+ identical pipeline runs on an already-reviewed scaffold. Pass a compact `git diff`/file list in the brief so the reviewer stays within ~10–15 turns instead of doing wide exploration.
