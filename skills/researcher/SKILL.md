---
name: researcher
description: "Source-verified web research using Exa, Tavily, Crawl4AI, and built-in host web search. Modes: quick-scan and deep-research. Use for topic research, comparing approaches, gathering primary sources, and fact-checking."
---

# Researcher (`Exa` + `Tavily` + `Crawl4AI`)

Fast, source-backed research that degrades gracefully if one search backend is unavailable.

## Tool Order & Setup

1. **Primary search:** use **Exa MCP** (`web_search_exa`, `web_search_advanced_exa`, `web_fetch_exa`) and **Tavily MCP** (`tavily-search` / `tavily-extract`) when connected.
2. **Full-page reading (JS-heavy pages):** use **Crawl4AI** (`crwl <url> -o markdown` or Crawl4AI MCP `crawl_pages`) when a page needs full rendering.
3. **Library & API docs:** use **Context7 MCP** (`resolve-library-id` -> `query-docs`) instead of generic web search.
4. **Fallback:** use the host's native web search/fetch tool (`web.run` in Codex, `WebSearch`/`WebFetch` in Claude Code, `search_web` in Antigravity).
5. **Secrets & budgets:** never print or pass API keys (`EXA_API_KEY`, `TAVILY_API_KEY`) in prompts or shell commands. Run a small 1-query smoke check before assuming a configured MCP is authorized.

## Modes

Choose automatically from the user's request (no special syntax required):

- **`quick-scan`** (default for "quick look", "is this worth exploring", "short summary"):
  - Run 1-2 targeted searches, pick 3-5 strong primary sources, return a concise digest with links and clear next steps.
- **`deep-research`** (for comparisons, architecture/tool choices, multi-angle analysis):
  - Split the topic into 2-4 sub-questions, search from multiple angles, cross-check contradictions, read primary pages in full, and synthesize practical conclusions with limitations and citations.

## Core Rule: `signal-only`

- Prefer official docs, primary repositories, changelogs, and first-hand engineering writeups.
- Discard SEO filler, marketing fluff, and unverified rewrites.
- Mark uncertain or single-source claims explicitly; never fabricate URLs, benchmarks, or quotes.
