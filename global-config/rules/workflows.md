# On-demand workflows

Check that each integration is available in the active runtime. Listing it here does not install it. Read only the applicable `SKILL.md` when needed. For a plugin skill, use the installed path published in the active runtime's skill list.

## Workflow Components

- **Ponytail:** Understand the existing implementation first and make the smallest complete change without dropping validation, error handling, security, or accessibility. Read the applicable installed Ponytail skill when using it.
- **Z.A.E.B.A.L.:** Audit mistakes when criticism is addressed to the agent or an audit is explicitly requested. Mentions, links, quotations, and profanity about the outside world are not audit requests. Read `~/.codex/skills/zaebal/SKILL.md` when triggered.
- **Graphify:** Run only on explicit request for a specific project (never on `$HOME`). Read `~/.codex/skills/graphify/SKILL.md` first. Prefer `query`, `path`, or `explain` on an existing `graphify-out/`. Presence of a graph does not authorize building or updating it.
- **Choirboy Prompt:** Load established team decisions from `<TOOLS_ROOT>/choirboy-prompt` only when the task needs them. Never auto-run at session start. Read `<TOOLS_ROOT>/choirboy-prompt/skills/load-context/SKILL.md` before manually loading. Do not author or refresh dossiers unless explicitly asked.
- **Refero:** Research-first UI/product design via optional Refero MCP (`https://api.refero.design/mcp`) and `refero-design` skill. Read `~/.agents/skills/refero-design/SKILL.md` and ground visual/layout decisions in real style/screen/flow references before coding.
- **SL UI Library:** Integrate real component source via `sl-ui-library` / `use-sl-ui` when requested or selected by the project. Preserve source behavior.
- **REA (Reverse Engineer Anything):** Reverse engineer shipped binaries, packages, Electron/JS apps, and approved runtimes when source is unavailable. Skip for ordinary source repos.
- **Craft Anything:** Evidence-first investigation of shipped software via `craft-anything` MCP with durable brief, hypotheses, and findings. Read source directly when available.

## Additional On-Demand Stack

- **Context7 MCP:** Up-to-date library/SDK/API docs (`resolve-library-id` → `query-docs`). Check package version in the lockfile first. Read `~/.agents/skills/context7-mcp/SKILL.md` when using the skill. Never send secrets or private code.
- **Exa / Tavily / Crawl4AI (Research):** Read `~/.codex/skills/researcher/SKILL.md` for Researcher and `~/.codex/skills/crawl4ai/SKILL.md` for Crawl4AI. Use `exa` (`web_search_exa`, `web_search_advanced_exa`, `web_fetch_exa`) for semantic/open-ended source discovery and `tavily` (`tavily_search`, `tavily_extract`, `tavily_map`) for pinpoint domain/date-filtered search and complex page extraction. Do not duplicate identical queries across both. Use `crawl4ai` (`crawl_pages`) for JS-heavy full-page reads when configured, and built-in web search as a lightweight fallback. Paid/cloud crawl tiers require an explicit request (estimate cost → call → check balance, no top-ups).
- **Discovery & Modeling:** Use `grill-with-docs` for deeper pre-implementation interviews against real code and `domain-modeling` to pin down domain terminology.
- **GSD (optional):** Use `gsd-next` / `.planning/` only when the project already has `.planning/` or the user explicitly asks. Read `~/.codex/rules/wiki-and-gsd-reference.md` and the relevant installed GSD skill before using it.
- **Project Registry (Core):** `~/.codex/PROJECTS.md` is a read-only index for explicit user requests. Never load it at session start, scan projects in the background, or modify registry or projects without explicit request.
