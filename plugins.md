# Каталог плагинов, скиллов и MCP (`mrcertis-stack`)

🇷🇺 **Русский** · [🇬🇧 **English**](plugins.en.md)

Единая карта инструментов стека. Машиночитаемый список лежит в [plugins.json](plugins.json) и ставится одной командой через [`./install.sh --apply`](install.sh) (сухой прогон — `./install.sh`, опциональные — `--with-optional`, выборочно — `--only id1,id2`). Мы не копируем чужие бинарники в репозиторий и никогда не храним API-ключи.

---

## 1. Встроено прямо в `mrcertis-stack` (ставится автоматически)

| Компонент | Где в репо | Для чего |
|---|---|---|
| **Global Core + Role Agents** | [global-config/](global-config/) | Единый `AGENTS.md`, адаптер `CLAUDE.md`, 4 тонких агента (`planner`, `implementer`, `scout`, `reviewer`) и шаблоны MCP для всех 3 сред |
| **Antigravity Plugin + Cost Reporter** | [antigravity/](antigravity/) | Автонарезка правил `<24 KB`, дефолт `Gemini 4 Neon (Medium)`, мост хуков и подсчёт токенов/`$` включая воркеров `swarm` (`agy-usage-report.py`) |
| **`carbon-architect`** | [skills/carbon-architect/SKILL.md](skills/carbon-architect/SKILL.md) | Обязательная двусторонняя `swarm`-лестница (`Neon` → `Carbon High` на плане и приёмке; `Carbon` → `neon-implementer` на кодинге >15 строк / >1 файла) |
| **`stack-start`** | [skills/stack-start/SKILL.md](skills/stack-start/SKILL.md) | Быстрый старт нового проекта: создаёт чистый каркас репо (`AGENTS.md`, `CURRENT-WORK.md <= 250`, `./gate`, `.gitignore`) |
| **`researcher`** | [skills/researcher/SKILL.md](skills/researcher/SKILL.md) | Веб-ресёрч (`quick-scan` и `deep-research`) через связку `Exa` + `Tavily` + `Crawl4AI` с проверкой первоисточников |

---

## 2. Обязательное ядро (ставится «под ключ» по `./install.sh --apply`)

| Инструмент и репозиторий | Тип | Зачем нужен | Установка / примечание |
|---|---|---|---|
| **[Ponytail](https://github.com/DietrichGebert/ponytail)** | Плагин + хуки | Режим «ленивого сеньора»: минимум нового кода после чтения существующего, без урезания валидации и безопасности | Ставится `./install.sh --apply` (Codex: `v5.2.0`; Claude: `/plugin install ponytail@ponytail`; подтвердите доверие в `/hooks`) |
| **[Z.A.E.B.A.L.](https://github.com/howdeploy/Z.A.E.B.A.L)** | Skill + hook | Обязательный честный самоаудит агента при критике: находит неверное убеждение вместо оправданий | Клонируется в `~/tools/Z.A.E.B.A.L`, копируется в `~/.zaebal/core` и папки скиллов ([подробнее](docs/ZAEBAL.md)) |
| **[RTK](https://github.com/rtk-ai/rtk)** | CLI | Сжимает шумный вывод `git`, `pytest`, `npm` для экономии контекста; не конфликтует со Sky (сырой вывод остаётся доступен напрямую) | `brew install rtk` (macOS) + `rtk init -g --codex` / `--agent claude --auto-patch --no-trust-filters` |
| **[Graphify (`graphifyy`)](https://github.com/Graphify-Labs/graphify)** | CLI + skill | Граф кода проекта (`query`, `path`, `explain`, `update`) по явному запросу | `uv tool install graphifyy` + `graphify install --platform codex\|claude\|antigravity` |
| **[Context7](https://github.com/upstash/context7)** | MCP | Актуальная документация библиотек и SDK под точную версию | `https://mcp.context7.com/mcp` (OAuth через `codex mcp login context7` или `CONTEXT7_API_KEY`) |
| **[Choirboy Prompt](https://github.com/howdeploy/choirboy-prompt)** | Репозиторий досье | Подгрузка зафиксированных командных решений **строго по запросу** | Клонируется в `~/tools/choirboy-prompt` **без** запуска его `install.sh` (чтобы не вешать авто-хуки) |
| **[Crawl4AI](https://github.com/unclecode/crawl4ai)** | CLI (`crwl`) | Парсинг сайтов и JS-страниц в чистый Markdown / JSON для ресёрча | `uv tool install --python ">=3.11" crawl4ai` (Chromium: отдельно `crawl4ai-setup` по желанию) |
| **[Exa](https://github.com/exa-labs/exa-mcp-server) + Tavily MCP** | MCP | Основная связка поиска для встроенного скилла `researcher` | MCP-записи добавляются автоматически; задайте `EXA_API_KEY` и `TAVILY_API_KEY` ([инструкция](docs/INSTALL.md#exa-и-tavily-mcp-для-researcher)) |
| **REA (`rea-agents@6.5.0`)** | MCP | Реверс-инжиниринг бинарников, пакетов и Electron/JS-приложений, когда нет исходников | `npx -y rea-agents@6.5.0 mcp` (требуется **Node >= 22.19.0** / 24.11+ / 26+) |
| **[Craft Anything](https://github.com/storytold/craft-anything)** | CLI + MCP (Rust) | Изучение и чистая пересборка сайтов/приложений с доказательствами и сверкой с оригиналом | Релиз `v0.6.1` ставится в `~/.local/bin/craft-anything-cli` с проверкой `SHA256` и `codesign` + MCP `craft-anything-cli mcp` |
| **[Matt Pocock Skills](https://github.com/mattpocock/skills)** | 2 скилла | Глубокое интервью по плану с проверкой кода (`grill-with-docs`) и доменное моделирование (`domain-modeling`) | Ставятся **только эти 2 скилла** (`--skill grill-with-docs --skill domain-modeling`), без лишних пакетов |

---

## 3. Опционально / рекомендуем дополнительно (`./install.sh --apply --with-optional`)

| Инструмент и репозиторий | Зачем нужен | Установка / ссылка |
|---|---|---|
| **[GSD Core](https://github.com/open-gsd/gsd-core)** | Тяжёлый пошаговый конвейер ведения фаз в `.planning/` — **пригодится для больших, долгих проектов** (для обычных задач хватает базового стека) | `npx @opengsd/gsd-core@latest --codex --global` (и `--claude --global`) |
| **[Refero](https://github.com/referodesign/refero_skill)** · [MCP](https://refero.design/mcp) | Рекомендуем дополнительно (не обязательно): поиск референсов реальных экранов и флоу UI (живой поиск требует платный тариф) | `codex plugin marketplace add referodesign/refero_skill && codex plugin add refero@refero` |
| **[SL UI Library](https://github.com/SLtowl/sl-ui-library)** | Рекомендация для фронтенда: интеграция реального исходного кода UI-компонентов (HTML/CSS/JS/React/Next.js; Node 22+) | Подключается в конкретный проект по документации репозитория |
