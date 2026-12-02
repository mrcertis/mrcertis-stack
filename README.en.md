# MrCertis Stack (`mrcertis-stack`)

[🇷🇺 **Русский**](README.md) · 🇬🇧 **English**

A battle-tested global configuration, thin role-based subagent suite, anti-imitation verification harness, and curated skill catalog for **all three major AI coding runtimes**: **Codex**, **Claude Code**, and **Antigravity (Gemini 4)**.

> **What your team gets out of the box:** your main chat stays lean instead of drowning in 200k-token log dumps; architecture and plan reviews always run on the **strongest flagship model** (`Carbon` / `Fable 5.2` / `Astra`); bounded coding runs 2–3× faster and cheaper on workhorse models via **Sky Task Contracts**; **4 Anti-Imitation Locks** prevent agents from faking tests or bypassing pipelines; and Antigravity sessions automatically report exact token & USD costs.

📖 **Read the plain-English architecture note first:** [Team Explainer (`docs/EXPLAINER.en.md`)](docs/EXPLAINER.en.md) · [Complete Global Skills & MCP Catalog (`plugins.en.md`)](plugins.en.md).

---

## One-Prompt Quick Start (Paste to Your Agent)

1. Make sure `git`, `node` (`22.19+` / `24.11+` / `26+`), `python3` (3.9+, 3.11+ recommended), `uv`, and at least one host (**Codex**, **Claude Code**, or **Antigravity**) are installed.
2. Option A — **Turnkey 1-command install**:

```bash
git clone https://github.com/mrcertis/mrcertis-stack.git ~/tools/mrcertis-stack
cd ~/tools/mrcertis-stack
./install.sh          # safe dry-run preview
./install.sh --apply  # installs configs, agents, hooks & core plugins from plugins.json
```

*(Add optional `GSD Core`, `Refero`, `SL UI Library`: `./install.sh --apply --with-optional`.)*

3. Option B — **One-prompt install via your agent**:

```text
Install and configure https://github.com/mrcertis/mrcertis-stack for me: read docs/AGENT-SETUP.md in the repository, back up my existing configs, run ./install.sh --apply for my active hosts (Codex / Claude Code / Antigravity), and verify the setup.
```

Your agent will clone the repo into `~/tools/mrcertis-stack` (outside iCloud/OneDrive!), create a `0700` private backup of your existing files, install the global rules, thin role subagents, hooks, bundled skills (`stack-start`, `carbon-architect`, `researcher`), and core plugins from [plugins.json](plugins.json) / [plugins.en.md](plugins.en.md).

- **Agent Setup Runbook:** [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md) ([Russian version](docs/AGENT-SETUP.ru.md))
- ** Architecture & Why It Works:** [docs/EXPLAINER.en.md](docs/EXPLAINER.en.md) ([Russian version](docs/EXPLAINER.md))
- **Full Global Skills & Repo Links:** [plugins.en.md](plugins.en.md) ([Russian version](plugins.md))
- **Changelog:** [CHANGELOG.md](CHANGELOG.md)

---

## The Four Pillars of `mrcertis-stack` v2.0

1. **Thin Orchestrator (Main Chat = Foreman, Not Pack Mule):**
   The main session holds user dialogue, task state, and acceptance — never multi-megabyte dumps or 100+ exploratory reads. Broad exploration goes to lightweight read-only scouts (returning `file:line` paths + a ≤15-line digest), and multi-step checks are wrapped into a single `gate` script printing ≤2 KB of error tail.
2. **Cross-Host Model Ladder (Flagship Brain on Plans & Reviews, Workhorse on Code):**
   - **Antigravity:** the installer sets **`Gemini 4 Neon (Medium)`** as the default CLI model (`~/.gemini/antigravity-cli/settings.json`), scouting **always** runs on `Model="flash"` (`Hydrogen`, `$1.50/1M` — `Model="pro"` is banned as an economy alias), and [`carbon-architect`](skills/carbon-architect/SKILL.md) enforces a mandatory two-way `swarm` (+ `kill`) ladder: on `Neon` it summons **`Gemini 4 Carbon (High)`** for planning and final anti-imitation review, while on `Carbon` coding >15 lines or >1 file is offloaded to `neon-implementer` (`gemini-4-neon-medium`). `agy-usage-report.py` tracks `swarm` workers as well.
   - **Claude Code:** `planner` builds and stress-tests plans on **`Fable 5.2 (high)`**, `implementer` writes code in an isolated git worktree on **`Opus 5.5 (medium)`** (without the 30 KB `Skill`-catalog tax), `scout` searches on **`Sonnet 5.5`**, and `reviewer` audits diffs on **`Opus 5.5 (high)`**.
   - **Codex:** `planner` and `reviewer` run on **`GPT-6.2-Astra (high)`**, `implementer` runs on **`GPT-6.2-Sol`**, and `scout` runs on **`GPT-Reserve`**.
3. **Sky Task Contracts (Zero `sky-rs` Binary Overhead):**
   Every independent plan task is handed to a fresh worker via a 20–30 line contract (`Goal`, `Known Facts`, `Allowed Reads`, exact `Write Scope`, `Numbered Checks` `C1..Cn`, and a strict 1-line `Stop Rule` instead of guessing). Works out of the box in **any existing or brand-new repository** without requiring GSD (`.planning/` GSD remains optional when desired).
4. **4 Anti-Imitation Locks:**
   Workers cannot touch or weaken existing tests/gates outside `Write Scope`; cannot write ad-hoc bypass scripts or hand-crafted JSON/HTML when a required pipeline fails; the orchestrator runs `git diff --name-only` and checks physical `run_id`/`sha256` receipts on disk itself; and a fresh flagship reviewer audits specifically for stubs, `skip`, and `except: pass`.

> **Why are LLM-facing `.md` / `.toml` files written in English?**
> System instructions read by the model on every turn ([global-config/AGENTS.md](global-config/AGENTS.md), agent definitions, and `SKILL.md` files) are written in compact English because English consumes **35–45% fewer tokens** than Cyrillic and yields higher instruction-following precision, while a `(Core)` rule instructs the agent to **always reply to you in your own language (Russian or English) in plain ELI5 prose**.

---

## Repository Layout

| Path | Purpose |
|---|---|
| [install.sh](install.sh) + [plugins.json](plugins.json) | Turnkey one-command installer (configs + core plugins/CLI/MCP; dry-run by default) |
| [global-config/AGENTS.md](global-config/AGENTS.md) | Shared Core rules for all hosts (token-lean English) |
| [global-config/CLAUDE.md](global-config/CLAUDE.md) + `claude-agents/` | Claude Code host adapter + 4 thin role agents (`planner`, `implementer`, `scout`, `reviewer`) |
| `global-config/codex-agents/` | 4 thin Codex TOML role agents (`Astra`, `Sol`, `Reserve`) |
| `antigravity/` + [carbon-architect](skills/carbon-architect/SKILL.md) | Antigravity plugin (`<24 KB` rule splitter, hooks bridge, `Carbon` swarm skill, and `$` cost reporter `agy-usage-report.py`) |
| [skills/stack-start](skills/stack-start/SKILL.md) + [skills/researcher](skills/researcher/SKILL.md) | New-project skeleton bootstrapper (`AGENTS.md`, `CURRENT-WORK.md`, `./gate`) and web research (`Exa` + `Tavily` + `Crawl4AI`) |
| [plugins.en.md](plugins.en.md) / [plugins.md](plugins.md) | Curated catalog of core & optional plugins, skills, and MCP servers with GitHub links |
| [docs/EXPLAINER.en.md](docs/EXPLAINER.en.md) / [EXPLAINER.md](docs/EXPLAINER.md) | Plain-language team explainer with real token/latency benchmarks |
| [scripts/install_config.py](scripts/install_config.py) + [install_plugins.py](scripts/install_plugins.py) | Modular config & plugin installers (dry-run by default + `0700` private backups) |

Licensed under [MIT](LICENSE); third-party credits and licenses are listed in [NOTICE.md](NOTICE.md).
