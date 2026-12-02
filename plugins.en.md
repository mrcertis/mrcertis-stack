# Global Skills, Plugins & MCP Catalog (`mrcertis-stack`)

[🇷🇺 **Русский**](plugins.md) · 🇬🇧 **English**

Complete map of verified tools and skills in **MrCertis Stack**. First-party adapters and orchestration skills ship directly inside this repository; third-party tools install from their official upstream repositories (we never vendor third-party code without permission or bundle private credentials).

---

## 1. Bundled in `mrcertis-stack` (Installed via `install_config.py`)

| Component | Path in Repo | Purpose |
|---|---|---|
| **Global Core + Thin Role Agents** | [global-config/](global-config/) | Shared English `AGENTS.md`, `CLAUDE.md` adapter, and 4 thin role subagents (`planner`, `implementer`, `scout`, `reviewer`) for both Claude Code and Codex |
| **Antigravity Plugin + Cost Reporter** | [antigravity/](antigravity/) | Auto-splits `AGENTS.md` into `<24 KB` rule files, sets default `Gemini 4 Neon (Medium)` in `settings.json`, bridges hooks, and computes exact token & USD tables including `swarm` workers (`agy-usage-report.py`) |
| **`carbon-architect`** | [skills/carbon-architect/SKILL.md](skills/carbon-architect/SKILL.md) | Mandatory two-way `swarm` delegation (`Neon` → `Carbon High` for planning & final anti-imitation review; `Carbon` → `neon-implementer` on `Neon Medium` for coding >15 lines or >1 file) |
| **`stack-start`** | [skills/stack-start/SKILL.md](skills/stack-start/SKILL.md) | Bootstraps new projects: installs local `impeccable`, sets up a lean repo skeleton (`AGENTS.md`, `CURRENT-WORK.md <= 250`, `gate`), and offers optional GSD |

---

## 2. Core Foundation (Recommended for Everyone)

| Tool & Upstream Repo | Type | Why Use It | Install Command |
|---|---|---|---|
| **[Ponytail](https://github.com/DietrichGebert/ponytail)** | Plugin + Hooks (Codex, Claude, Antigravity) | "Lazy senior dev" discipline: smallest complete change after reading existing patterns, never cutting validation or security | Codex: `codex plugin marketplace add DietrichGebert/ponytail --ref v5.2.0 && codex plugin add ponytail@ponytail`<br>Claude: `/plugin marketplace add DietrichGebert/ponytail` → `/plugin install ponytail@ponytail` |
| **[Z.A.E.B.A.L.](https://github.com/howdeploy/Z.A.E.B.A.L)** | Mandatory Skill + Hook | Self-audit protocol on user frustration/criticism: finds the wrong assumption instead of making excuses | `git clone https://github.com/howdeploy/Z.A.E.B.A.L.git ~/tools/Z.A.E.B.A.L` ([guide](docs/ZAEBAL.md)) |
| **[Context7](https://github.com/upstash/context7)** | MCP + Skill | Up-to-date library/SDK documentation matched to your lockfile version | See [global-config/mcp.example.toml](global-config/mcp.example.toml) |
| **[RTK](https://github.com/rtk-ai/rtk)** | CLI | Compresses noisy `git`, `pytest`, and build outputs to save context tokens | Install binary from repo → `rtk init -g --codex` |
| **[Graphify (`graphifyy`)](https://github.com/Graphify-Labs/graphify)** | CLI + Skill | Persistent AST + semantic knowledge graph per repo (`query`, `path`, `explain`, `update`) | `uv tool install graphifyy && graphify install --platform codex` (or `claude` / `antigravity`) |

---

## 3. UI, Frontend Craft & Design Engineering

| Tool & Upstream Repo | Type | Why Use It | Install Command |
|---|---|---|---|
| **[Impeccable](https://github.com/pbakaus/impeccable)** · [docs](https://impeccable.style/docs/) | Project Skill + CLI | Visual hierarchy, UX architecture, responsive polish, anti-AI-slop preflight | Auto-installed per project via `stack-start` or `npx impeccable@latest install` |
| **[Refero (`refero-design`)](https://github.com/referodesign/refero_skill)** · [MCP](https://refero.design/mcp) | MCP + Skill | Research-first UI design grounded in real product screens and user flows (methodology works free; live MCP search requires paid plan) | `npx skills@latest add referodesign/refero_skill` + MCP `https://api.refero.design/mcp` |
| **[Emil Design Engineering](https://github.com/emilkowalski/skills)** | Skill (`emil-design-eng`) | Emil Kowalski's craft rules for micro-interactions, motion curves, and tactile UI feel | `npx skills@latest add emilkowalski/skills` |
| **[21st.dev Registry](https://github.com/21st-dev/21st)** | Skill / MCP | Shared team React component registry | Follow `21st.dev` docs |

---

## 4. Optional Project Lifecycle, Domain Modeling & Long-Term Memory

| Tool & Upstream Repo | Type | Why Use It | Install Command |
|---|---|---|---|
| **[GSD Core](https://github.com/open-gsd/gsd-core)** | CLI + Skills + Agents | Optional `.planning/` milestone/phase engine (`gsd-new-project`, `gsd-next`, `gsd-code-review`) for large multi-phase products | `npx @opengsd/gsd-core@latest --codex --global` (and `--claude --global`) |
| **[Matt Pocock Skills (`grill-with-docs`, `domain-modeling`)](https://github.com/mattpocock/skills)** | Skills | Stress-testing plans against actual repo docs/code and building domain models | `npx skills@latest add mattpocock/skills` |
| **[ObsidianDataWeave](https://github.com/howdeploy/ObsidianDataWeave)** | Python Pipeline | Compiles immutable raw notes into an Obsidian LLM Wiki with FTS5 lexical recall | `git clone https://github.com/howdeploy/ObsidianDataWeave.git ~/tools/ObsidianDataWeave` |

---

## 5. Research, Scraping, Video & Extras

| Tool & Upstream Repo | Purpose | Setup / Link |
|---|---|---|
| **[Crawl4AI](https://github.com/unclecode/crawl4ai)** | Fast LLM-ready web crawling and structured extraction | `pip install crawl4ai` / Docker MCP |
| **[Exa MCP](https://github.com/exa-labs/exa-mcp-server)** | High-signal web, paper, and code search MCP | Configure in `config.toml` / `settings.json` |
| **[researcher (KISA)](https://github.com/howdeploy/kisa-stack/tree/main/skills/researcher)** | `quick-scan` and `deep-research` workflows with primary-source verification | Install from `howdeploy/kisa-stack` |
| **[last30days](https://github.com/mvanhorn/last30days-skill)** | Live sentiment and discussion synthesis from the last 30 days (Reddit, X, YouTube, HN, GitHub) | `git clone https://github.com/mvanhorn/last30days-skill.git` |
| **[Remotion](https://github.com/remotion-dev/remotion)** | Programmatic React video production | Per video project (`npx create-video@latest`) |
| **[TypeSafe AI (`typesafe-ai`)](https://typesafe.ai)** | Typed probabilistic common-sense judgments (Jev / System One) | Follow `typesafe.ai` docs |
| **[MTGA](https://github.com/howdeploy/MTGA)** *(optional, off by default)* | Optional chat persona toggle (`$mtga on` / `$mtga off`); never alters code or commits | `git clone https://github.com/howdeploy/MTGA.git ~/tools/MTGA` |

> **Intentionally excluded:** `gstack` (deprecated due to massive context bloat), `Pencil`, and `Agentation` (disabled in favor of clean headless/DevTools browser checks).
