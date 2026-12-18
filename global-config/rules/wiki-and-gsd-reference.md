# On-Demand Reference: Graphify & Optional GSD

Read this file only when the user explicitly requests Graphify or GSD (or when a project already uses `.planning/`).

## Graphify

- Per-project graph in `graphify-out/`; never index the whole home directory, and never store manual notes in `graphify-out/`.
- Run only on explicit request. Presence of a graph does not authorize building or updating it.
- When `graphify-out/graph.json` exists, prefer `graphify query "<q>"`, `graphify path "<A>" "<B>"`, `graphify explain "<term>"`, or read `graphify-out/wiki/index.md` / `GRAPH_REPORT.md`, then verify against real source files.
- After code edits (when Graphify is used in the project): `graphify update .` (AST only, no paid API). Full semantic graph rebuild only on explicit request.

## Optional GSD (`.planning/` projects)

- Use GSD only when `.planning/` already exists in the project or the user explicitly requests GSD.
- Runtime: `~/.codex/gsd-core/bin/gsd-tools.cjs` (when installed). Entry point: `gsd-next` (or `gsd-progress` for freeform tasks, `gsd-quick --discuss` for small edits, `gsd-debug` for bugs).
- Name phases in plain words describing what the phase does (number only in parentheses if needed).
- Four confirmation gates (plain language, explicit "ok" required): after interview (before `CONTEXT.md`), after plan (before execution), after execution (before acceptance), after acceptance (before next phase).
- Speed rules: run heavy checks (full build/e2e) once at end of plan; fast checks (<1 min) after each task; run full UI screen matrix at most once at end of phase and only if layout/styles/new pages changed; plans up to 5 tasks run inline (`workflow.inline_plan_threshold: 5`).
- Reviews: `gsd-code-review`, `gsd-secure-phase`, `gsd-ui-review`, `gsd-verify-work`. `gsd-autonomous` / `--auto` / `--all` only on explicit request.

## Notes on Cold Archives

Private LLM Wiki integrations are intentionally omitted from the public stack. Active rules, stack settings, and project state live in `~/.codex/AGENTS.md` and each repository's own code, `AGENTS.md`, and `CURRENT-WORK.md`. Whenever an optional local archive conflicts with repo files or configs, trust the repo/configs.
