# MrCertis Stack (`mrcertis-stack`)

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

**Русский** · [English](README.en.md)

Набор глобальных правил, профильных субагентов, проверок целостности и каталога скиллов для **Codex**, **Claude Code** и **Antigravity (Gemini 4)**.

Структура и модульный подход к организации правил вдохновлены проектом [howdeploy/kisa-stack](https://github.com/howdeploy/kisa-stack).

---

## Компоненты v2.1

1. **Модульные глобальные правила (`global-config/`):**
   - [`global-config/AGENTS.md`](global-config/AGENTS.md) — компактное ядро общих правил (`Core`) для всех хостов.
   - `global-config/rules/` — подключаемые по требованию модули:
     - [`delegation.md`](global-config/rules/delegation.md) — тонкий оркестратор, контракт задачи Sky, preflight-проверки `C1..Cn`, 4 замка анти-имитации и допустимые пропуски повторных ревью.
     - [`host-codex.md`](global-config/rules/host-codex.md) — лестница моделей Codex, правила гигиены серверов и схема делегирования через опциональный `sky_sol`.
     - [`workflows.md`](global-config/rules/workflows.md) — маршрутизация инструментов по требованию (Ponytail 5.4.0, Z.A.E.B.A.L., Graphify, Choirboy Prompt, Refero, SL UI Library, REA, Craft Anything, Context7, Exa/Tavily/Crawl4AI).
     - [`wiki-and-gsd-reference.md`](global-config/rules/wiki-and-gsd-reference.md) — справочник по Graphify и опциональному GSD (`.planning/`).
   - [`global-config/CLAUDE.md`](global-config/CLAUDE.md) — адаптер Claude Code с единственным `@`-импортом `@~/.codex/AGENTS.md`.
2. **Тонкий оркестратор и контракт Sky:**
   - Главный чат ведёт диалог, планирование и приёмку; известные файлы (1–3 чтения) обрабатываются напрямую, широкий поиск уходит read-only скаутам с обязательным `INCOMPLETE` при неполной пагинации.
   - Независимые задачи передаются свежим воркерам в виде контракта на 20–30 строк (`Goal`, `Known Facts`, `Allowed Reads`, `Write Scope`, `Numbered Checks` `C1..Cn`, `Stop Rule`).
   - Ответ воркера начинается со строки `DONE`, `BLOCKED` или `NEEDS_CONTEXT`; многошаговые проверки сводятся к единому скрипту с сохранением полного лога на диске и хвостом ошибки `<= 2 KB`.
3. **4 замка анти-имитации:**
   - Существующие тесты, `gate`-скрипты и правила остаются вне `Write Scope` воркера.
   - При сбое обязательного инструмента или пайплайна работа останавливается без обходных скриптов и заглушек.
   - Оркестратор самостоятельно сверяет `git diff --name-only`, коды выхода `C1..Cn` и физические артефакты на диске (`run_id` / `sha256`).
   - После прохождения проверок нетривиальный дифф проходит read-only ревью свежим контекстом (пропуск допускается для повторного прогона `r2` после точечных правок, проверяемых тестами/диффом в Main, и для 2-го и последующих однотипных конвейерных прогонов).
4. **Опциональные шаблоны Sky 5.0.5 MCP (без бинарников):**
   - [`global-config/mcp.antigravity.example.json`](global-config/mcp.antigravity.example.json) — шаблоны `sky` (`gemini-helium-xhigh`) и `sky_neon` (`gemini-4-neon-high`) через штатный `agy --print` (без `--agent` и GPT-бэкендов).
   - [`global-config/mcp.example.toml`](global-config/mcp.example.toml) — закомментированные шаблоны `[mcp_servers.sky]` и `[mcp_servers.sky_sol]` для Codex.
   - Бинарники Sky в репозиторий не входят и устанавливаются отдельно.

---

## Лестница моделей по хостам

| Хост | Планирование и финальное ревью | Исполнение ограниченных контрактов | Разведка и триаж |
| --- | --- | --- | --- |
| **Antigravity** | `Gemini 4 Neon (XHigh)` (`gemini-4-neon-xhigh`, `neon-architect` / `neon-reviewer`; `gemini-4-carbon-high` только по явному запросу) | `Gemini Helium (XHigh)` (`gemini-helium-xhigh`, `helium-implementer` через `swarm` или MCP `sky`) | `Model="flash"` (`Hydrogen` / `Helium`); `Model="pro"` и `Model="inherit"` в Mode B запрещены |
| **Codex** | `gpt-6.3-astra` (`high`, `planner` / `reviewer`; `medium` в основном чате) | `gpt-6.2-sol` (`high`, `implementer` / опционально `sky_sol`; `low` для диагностики серверов) | `gpt-reserve` (`medium`, `scout`) |
| **Claude Code** | `Fable 5.2` (`claude-fable-5-2`, `high`, `planner`); ревью `Opus 5.5` (`claude-opus-5-5`, `high`, `reviewer`) | `Opus 5.5` (`claude-opus-5-5`, `medium`, `implementer` в изолированном worktree) | `Sonnet 5.5` (`claude-sonnet-5-5`, `medium`, `scout`) |

В Antigravity модель CLI по умолчанию — `Gemini 4 Neon (Medium)` (`gemini-4-neon-medium`). Двусторонняя эскалация реализуется скиллом [`skills/carbon-architect/SKILL.md`](skills/carbon-architect/SKILL.md) и правилом [`antigravity/rules/99-host-antigravity.md`](antigravity/rules/99-host-antigravity.md). Скрипт учёта затрат [`antigravity/scripts/agy-usage-report.py`](antigravity/scripts/agy-usage-report.py) отключён по умолчанию и запускается только по явному запросу пользователя или правилам проекта.

---

## Быстрый старт

Требования: `git`, `node` (`22.19+` / `24.11+` / `26+`), `python3` (`3.11+` рекомендуется), `uv` и хотя бы один поддерживаемый хост (**Codex**, **Claude Code** или **Antigravity**).

```bash
git clone https://github.com/mrcertis/mrcertis-stack.git ~/tools/mrcertis-stack
cd ~/tools/mrcertis-stack
./install.sh          # предварительный просмотр (dry-run)
./install.sh --apply  # установка конфигов, правил, агентов, хуков и базовых плагинов
```

Для установки опциональных компонентов (`GSD Core`, `Refero`, `SL UI Library`) используйте:

```bash
./install.sh --apply --with-optional
```

Сценарий автоматизированной установки через агента описан в [docs/AGENT-SETUP.ru.md](docs/AGENT-SETUP.ru.md) ([EN](docs/AGENT-SETUP.md)).

> **Язык системных инструкций:** LLM-ориентированные файлы (`global-config/*.md`, `global-config/rules/*.md`, определения агентов и `SKILL.md`) написаны на компактном английском для экономии токенов и стабильного следования правилам. По умолчанию ответы пользователю в чате формируются на русском языке в кратком и понятном формате (ELI5), если пользователь не указал другой язык.

---

## Базовый и опциональный набор инструментов

Полный реестр версий и ссылок находится в [plugins.json](plugins.json) и [plugins.md](plugins.md) ([EN](plugins.en.md)):

- **Базовый (`core`):** Ponytail `5.4.0`, Z.A.E.B.A.L., RTK, Graphify, Context7 MCP, Choirboy Prompt (только по запросу), Crawl4AI, Exa + Tavily MCP, REA, Craft Anything, Matt Pocock (`grill-with-docs`, `domain-modeling`).
- **Опциональный (`optional`):** GSD Core, Refero, SL UI Library.
- **Встроенные скиллы:** [`stack-start`](skills/stack-start/SKILL.md), [`carbon-architect`](skills/carbon-architect/SKILL.md), [`researcher`](skills/researcher/SKILL.md).

---

## Структура репозитория

| Путь | Назначение |
| --- | --- |
| [`install.sh`](install.sh), [`plugins.json`](plugins.json) | Установщик и декларация базовых/опциональных зависимостей (dry-run по умолчанию) |
| [`global-config/AGENTS.md`](global-config/AGENTS.md), `global-config/rules/` | Ядро общих правил и 4 модульных файла (`delegation`, `host-codex`, `workflows`, `wiki-and-gsd-reference`) |
| [`global-config/CLAUDE.md`](global-config/CLAUDE.md), `global-config/claude-agents/` | Адаптер Claude Code и 4 профильных субагента |
| `global-config/codex-agents/` | 4 TOML-агента Codex (`planner`, `implementer`, `scout`, `reviewer`) |
| [`global-config/mcp.antigravity.example.json`](global-config/mcp.antigravity.example.json), [`global-config/mcp.example.toml`](global-config/mcp.example.toml) | Шаблоны MCP, включая опциональный Sky 5.0.5 (без бинарников и секретов) |
| `antigravity/`, [`skills/carbon-architect/SKILL.md`](skills/carbon-architect/SKILL.md) | Плагин Antigravity (`<=24 KB` разбиение правил, адаптер хуков, двусторонний `swarm`, отчёт затрат по запросу) |
| [`scripts/install_config.py`](scripts/install_config.py), [`scripts/install_plugins.py`](scripts/install_plugins.py), [`scripts/validate.py`](scripts/validate.py) | Установка конфигов с резервным копированием (`0700`), установка плагинов и проверка публичной поставки |

---

## Документация

- Установка: [docs/INSTALL.md](docs/INSTALL.md) · [docs/AFTER-INSTALL.md](docs/AFTER-INSTALL.md) · [docs/UPGRADE.md](docs/UPGRADE.md)
- Настройка через агента: [docs/AGENT-SETUP.ru.md](docs/AGENT-SETUP.ru.md) · [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- Эксплуатация и проверка: [docs/USAGE.md](docs/USAGE.md) · [docs/VERIFY.md](docs/VERIFY.md) · [docs/HOOKS.md](docs/HOOKS.md) · [docs/SECURITY-CHECK.md](docs/SECURITY-CHECK.md)
- Обзор архитектуры: [docs/EXPLAINER.md](docs/EXPLAINER.md) · [docs/EXPLAINER.en.md](docs/EXPLAINER.en.md)
- История изменений: [CHANGELOG.md](CHANGELOG.md)

Лицензия материалов репозитория — [MITNC-1.0](LICENSE) (`LicenseRef-MITNC-1.0`). Атрибуция и лицензии сторонних компонентов — в [NOTICE.md](NOTICE.md).
