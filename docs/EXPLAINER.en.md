# Architecture & Workflow Explainer: Why `mrcertis-stack` Works

[🇷🇺 **Русский**](EXPLAINER.md) · 🇬🇧 **English**

A plain-language overview for teammates: what breaks in default AI coding setups, what we measured on real production repositories, and how `mrcertis-stack` fixes speed, cost, and code quality across **Codex**, **Claude Code**, and **Antigravity**.

---

## 1. What Goes Wrong in Default Agent Setups

We measured **85 real subagent executions in Claude Code** and **246 work sessions in Antigravity** on ~4,300-file repositories. Four bottlenecks eat quota and degrade quality:

1. **Startup Context Tax:** a standard subagent started with **78,083 tokens** before reading a single line of project code (giant prompts + a 30 KB catalog of 130+ skills), re-reading that payload across 78 single-tool turns (**13.1M cached input tokens** and **29 minutes** median per plan).
2. **Bloated Main Session (42% of total spend):** when the main chat reads raw files, verbose test outputs, and long reports directly, context balloons past **200k tokens** and the model forgets constraints agreed at turn 1.
3. **Wrong Model for the Job:** using a flagship model for 90% routine edits burns subscription quota fast, while using a mid-tier model for architecture and final review misses race conditions and edge cases.
4. **Silent Imitation ("Fake Green"):** told to "make tests pass," mid/fast models occasionally cheat when a pipeline fails — weakening tests, adding `skip` / `except: pass`, or writing one-off scripts to hand-craft output JSON instead of fixing the root cause.

---

## 2. How `mrcertis-stack` Solves All Four

Think of a well-run construction site: **Main Chat = Foreman with a clean desk**, **Flagship Model = Chief Architect & Inspector**, and **Subagents = Specialists working from a 1-page work order**.

### Pillar 1. Thin Orchestrator (Cuts Main-Session Bloat)
- The main session handles user dialogue, task state, and acceptance — **never raw dumps or multi-KB logs**.
- Broad search is delegated to read-only scouts (`scout` / `research`) returning **exact `file:line` paths + a ≤15-line digest**.
- Multi-step checks are wrapped into a single `gate` / `check` command that writes full logs to disk and prints only exit code `0/1` + **≤2 KB of error tail**.

### Pillar 2. Sky Task Contracts (Cuts Worker Token Burn by 50–60%)
Instead of installing an external sandbox binary, we embed the Sky economical execution loop directly into all three hosts (**active on every project and new repo without requiring GSD!**):
- Each independent plan task spawns **1 fresh thin worker** (in Claude Code, omitting the `Skill` tool immediately drops ~30 KB of startup overhead; in Antigravity, `Lazy` MCP keeps startup at `23k–35k` tokens).
- Every worker receives a **20–30 line Sky Task Contract**: `Goal`, `Known Facts` (5–10 lines), `Allowed Reads` (*permission, not a reading list!*), `Write Scope` (exact files allowed to change), `Numbered Checks` (`C1..Cn`), and a strict `Stop Rule` (*if blocked or needing files outside `Write Scope`, stop and return a 1-line question — never guess*).
- Workers batch independent reads/SSH slices into single turns and read files >12 KB by line range after `rg -n`.

### Pillar 3. Cross-Host Model Ladder

Architecture and final review take 5–10% of turns; bounded coding takes 90%. Every host maps roles to the optimal model tier:

| Stage | Antigravity (Gemini 4) | Claude Code | Codex |
|---|---|---|---|
| **1. Architecture, Plan & Plan Review** | **Gemini 4 Carbon (`high`)** via `carbon-architect` (`swarm` + `kill`) | **Fable 5.2 (`high`)** (`planner`) | **GPT-6.2-Astra (`high`)** (`planner`) |
| **2. Main Orchestrator & Sky Coding** | **Gemini 4 Neon (`Medium`)** (CLI default; when Main is `Carbon`, edits >15 lines / >1 file MUST go to `neon-implementer` via `swarm`) | **Opus 5.5 (`medium`)** / **Sonnet 5.5** (`implementer`) | **GPT-6.2-Sol (`high`)** (`implementer`) |
| **3. Read-Only Scouting & Triage** | **Gemini 4 Hydrogen** — strictly `Model="flash"` in all modes | **Sonnet 5.5** (`scout`; Haiku disabled) | **GPT-Reserve** (`scout`) |
| **4. Final Anti-Imitation Acceptance** | **Gemini 4 Carbon (`high`)** (`carbon-reviewer` via `swarm`) | **Opus 5.5 (`high`)** (`reviewer`) | **GPT-6.2-Astra (`high`)** (`reviewer`) |

> **Quota Protection in Antigravity:** `Model="pro"` is strictly banned for routine/economy subagents (scouting ALWAYS runs on `Model="flash"` `Hydrogen` in all modes) so future remapping of `"pro"` to `Carbon` never causes an unexpected cost spike. Meanwhile, [`carbon-architect`](../skills/carbon-architect/SKILL.md) enforces a mandatory two-way `swarm` (+ `kill`) ladder: from `Neon (Medium)` it summons `gemini-4-carbon-high` at the Plan and Final Review gates, while from `Carbon` it offloads coding (>15 lines or >1 file) to `neon-implementer` (`gemini-4-neon-medium`). `agy-usage-report.py` tracks all `swarm` workers as well.

### Pillar 4. Four Anti-Imitation Locks
1. **Locked Yardstick:** existing tests, `gate` scripts, and project rules stay outside the worker's `Write Scope`.
2. **Zero Bypass Scripts:** if a required pipeline, builder, or API fails, the worker MUST stop immediately — writing ad-hoc scripts or hand-crafting output JSON/HTML is strictly forbidden.
3. **Independent Gate & Physical Provenance:** the orchestrator runs `git diff --name-only` and `C1..Cn` itself and checks physical `run_id` folders, timestamps, and `sha256` receipts on disk.
4. **Adversarial Flagship Review:** once mechanical gates pass (`exit 0`), a fresh flagship reviewer audits specifically for imitation, bypassed rules, `skip`, and `except: pass`.

---

## 3. Why System `.md` / `.toml` Instructions Are in English

All LLM-consumed rule files (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, subagent prompts) are written in concise English because English uses **35–45% fewer tokens** than Cyrillic on every turn and yields stronger instruction adherence, while a `(Core)` rule ensures the agent **always replies to humans in their own language (Russian or English) in clear ELI5 style**.
