#!/usr/bin/env bash
set -euo pipefail

# Turnkey MrCertis Stack installer (dry-run by default; pass --apply to write).
#
# Usage:
#   ./install.sh [--apply] [--with-optional] [--configs-only | --plugins-only]
#                [--only <id,id>] [--skip <id,id>]
#                [--codex-home <dir>] [--claude-home <dir>] [--antigravity-home <dir>]
#                [--tools-root <dir>]

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required." >&2
  exit 1
fi
if ! command -v git >/dev/null 2>&1; then
  echo "Error: git is required." >&2
  exit 1
fi

APPLY=0
CONFIGS_ONLY=0
PLUGINS_ONLY=0
CODEX_HOME_ARG="${CODEX_HOME:-$HOME/.codex}"
CLAUDE_HOME_ARG=""
AGY_HOME_ARG=""
TOOLS_ROOT_ARG="$HOME/tools"
PLUGIN_ARGS=()

# Auto-detect installed hosts when not explicitly specified.
if [ -d "$HOME/.claude" ] || command -v claude >/dev/null 2>&1; then
  CLAUDE_HOME_ARG="$HOME/.claude"
fi
if [ -d "$HOME/.gemini" ] || command -v agy >/dev/null 2>&1; then
  AGY_HOME_ARG="$HOME/.gemini"
fi

require_arg() {
  if [ "$2" -lt 2 ]; then
    echo "Error: option $1 requires a value" >&2
    exit 2
  fi
}

while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1; shift ;;
    --configs-only) CONFIGS_ONLY=1; shift ;;
    --plugins-only) PLUGINS_ONLY=1; shift ;;
    --codex-home) require_arg "$1" $#; CODEX_HOME_ARG="$2"; shift 2 ;;
    --claude-home) require_arg "$1" $#; CLAUDE_HOME_ARG="$2"; shift 2 ;;
    --antigravity-home) require_arg "$1" $#; AGY_HOME_ARG="$2"; shift 2 ;;
    --tools-root) require_arg "$1" $#; TOOLS_ROOT_ARG="$2"; shift 2 ;;
    --only|--skip) require_arg "$1" $#; PLUGIN_ARGS+=("$1" "$2"); shift 2 ;;
    --with-optional|--with-crawl4ai-browser) PLUGIN_ARGS+=("$1"); shift ;;
    -h|--help)
      sed -n '3,11p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "Unknown option: $1 (use --help)" >&2
      exit 2
      ;;
  esac
done

if [ "$CONFIGS_ONLY" -eq 1 ] && [ "$PLUGINS_ONLY" -eq 1 ]; then
  echo "Error: --configs-only and --plugins-only cannot be used together." >&2
  exit 2
fi

CFG_ARGS=(--codex-home "$CODEX_HOME_ARG" --tools-root "$TOOLS_ROOT_ARG")
[ -n "$CLAUDE_HOME_ARG" ] && CFG_ARGS+=(--claude-home "$CLAUDE_HOME_ARG")
[ -n "$AGY_HOME_ARG" ] && CFG_ARGS+=(--antigravity-home "$AGY_HOME_ARG")

PLG_ARGS=(--codex-home "$CODEX_HOME_ARG" --tools-root "$TOOLS_ROOT_ARG")
[ -n "$CLAUDE_HOME_ARG" ] && PLG_ARGS+=(--claude-home "$CLAUDE_HOME_ARG")
[ -n "$AGY_HOME_ARG" ] && PLG_ARGS+=(--antigravity-home "$AGY_HOME_ARG")
if [ ${#PLUGIN_ARGS[@]} -gt 0 ]; then
  PLG_ARGS+=("${PLUGIN_ARGS[@]}")
fi

if [ "$APPLY" -eq 1 ]; then
  CFG_ARGS+=(--apply)
  PLG_ARGS+=(--apply)
fi

if [ "$PLUGINS_ONLY" -eq 0 ]; then
  echo "==> Step 1: Global configs, thin role agents, hooks & bundled skills"
  python3 "$REPO_DIR/scripts/install_config.py" "${CFG_ARGS[@]}"
fi

if [ "$CONFIGS_ONLY" -eq 0 ]; then
  echo "==> Step 2: Turnkey plugins, CLI tools & MCP entries (from plugins.json)"
  python3 "$REPO_DIR/scripts/install_plugins.py" "${PLG_ARGS[@]}"
fi

# Re-sync canonical AGENTS.md + Antigravity <24 KB chunks after plugin tools (e.g. rtk init).
if [ "$APPLY" -eq 1 ] && [ "$PLUGINS_ONLY" -eq 0 ] && [ "$CONFIGS_ONLY" -eq 0 ]; then
  echo "==> Step 3: Re-verify canonical AGENTS.md and Antigravity rule chunks"
  python3 "$REPO_DIR/scripts/install_config.py" "${CFG_ARGS[@]}"
fi
