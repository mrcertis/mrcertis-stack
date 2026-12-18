# Codex host rules

Apply this file only in Codex. Read it before delegating. The common requirements are in `~/.codex/AGENTS.md` and the Sky contract is in `~/.codex/rules/delegation.md`.

| Responsibility | Model | Reasoning effort |
| --- | --- | --- |
| Main session, user dialogue, coordination, and acceptance | `gpt-6.3-astra` | `medium` |
| Architecture, plan decomposition, and plan review (`planner`) | `gpt-6.3-astra` | `high` |
| Independent final diff review (`reviewer`) | `gpt-6.3-astra` | `high` |
| Bounded implementation through optional Sky MCP (`sky_sol`) | `gpt-6.2-sol` | `high` |
| Native fallback (`implementer`) | `gpt-6.2-sol` | `high` |
| Bounded server diagnosis and cause tracing (read-only) | `gpt-6.2-sol` | `low` |
| Broad read-only scouting and mechanical triage (`scout`) | `gpt-reserve` | `medium` |

Use the named native roles in `~/.codex/agents/` for planning, review, scouting, and fallback. Keep known targets requiring 1–3 reads in Main. Give each role a compact brief. Follow explicit user choices for the current task.

## Server hygiene in Codex

Choose the role before pulling logs into Main. Keep trivial 1–3 command checks in Main. For recurring or broad log analysis, manifest comparisons, or inventory discrepancies, delegate one bounded read-only batch per question in a fresh context (`scout` for counting/grouping/listing; `gpt-6.2-sol` `low` when tracing a cause across code, logs, or receipts). Reuse verified facts and send only unresolved questions onward.

Use native Codex roles for these reads. If a role is unavailable, report unavailable routing and actual model evidence. Never silently repeat a worker's investigation on `gpt-6.3-astra`.

Use only authorized SSH access, identities, paths, and resource budgets. A local read-only sandbox does not enforce remote permissions. Keep project files and raw logs on the remote host. Return a redacted digest with evidence locations. No new access, cross-server transfer, or unapproved external upload. Keep server edits with native `implementer` (`gpt-6.2-sol`, `high`) until a remote Sky target is separately authorized and verified for that project. Main owns risk decisions, destructive operations, release approval checks, and acceptance within existing authorization.

## Codex implementation workflow

1. For approved local implementation, select the optional `sky_sol` MCP server's `sky_delegate` when configured and available in this session. Never silently substitute a weaker tier for `gpt-6.2-sol`.
2. Use the authorized local project or isolated worktree as the absolute project path. Send only scoped inputs, exact permitted writes, and checks from the contract. Keep secrets and protected files out of writable inputs. Respect project restrictions on external providers and data transfer.
3. When `sky_sol` is unavailable before submission or the project is server-only, disclose the reason and use native `implementer` with the same contract if allowed. Keep server-only code on the server. If a required check fails, apply the stop rules in `~/.codex/rules/delegation.md`.
4. Keep the run ID. On interruption, query `sky_status` or `sky_result` on the same server before retrying. Resolve any outstanding run before reassignment. Never run both implementations for comparison.
5. Treat the returned patch as a candidate. Inspect all paths and changes, including new files. Apply only approved changes in the intended worktree, then independently verify the contract and obtain the required fresh review. Record actual provider, checks, repairs, and available usage for real tasks.
