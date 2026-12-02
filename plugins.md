# Каталог глобальных скиллов, плагинов и MCP (`mrcertis-stack`)

🇷🇺 **Русский** · [🇬🇧 **English**](plugins.en.md)

Полная карта проверенных инструментов и скиллов стека. Собственные скиллы и адаптеры поставляются прямо внутри этого репозитория, а сторонние ставятся одной командой из официальных репозиториев авторов (мы не копируем чужие исходники и никогда не храним приватные ключи).

---

## 1. Встроено прямо в `mrcertis-stack` (ставится через `install_config.py`)

| Компонент | Где в репо | Для чего |
|---|---|---|
| **Global Core + Role Agents** | [global-config/](global-config/) | Единый `AGENTS.md`, адаптер `CLAUDE.md` и по 4 тонких агента (`planner`, `implementer`, `scout`, `reviewer`) для Claude Code и Codex |
| **Antigravity Plugin + Cost Reporter** | [antigravity/](antigravity/) | Автонарезка правил `<24 KB`, дефолт `Gemini 4 Neon (Medium)` в `settings.json`, мост хуков и подсчёт токенов/`$` включая воркеров `swarm` (`agy-usage-report.py`) |
| **`carbon-architect`** | [skills/carbon-architect/SKILL.md](skills/carbon-architect/SKILL.md) | Обязательная двусторонняя `swarm`-лестница (`Neon` → `Carbon High` на плане и приёмке; `Carbon` → `neon-implementer` на `Neon Medium` для кодинга >15 строк / >1 файла) |
| **`stack-start`** | [skills/stack-start/SKILL.md](skills/stack-start/SKILL.md) | Быстрый старт нового проекта: ставит локально Impeccable, создаёт чистый каркас репо (`AGENTS.md`, `CURRENT-WORK.md <= 250`, `gate`) и предлагает GSD при желании |

---

## 2. Базовое ядро (рекомендуется поставить всем)

| Инструмент и репозиторий | Тип | Зачем нужен | Как поставить |
|---|---|---|---|
| **[Ponytail](https://github.com/DietrichGebert/ponytail)** | Плагин + хуки (Codex, Claude, Antigravity) | Режим «ленивого сеньора»: минимум нового кода после чтения существующего, без урезания валидации и безопасности | Codex: `codex plugin marketplace add DietrichGebert/ponytail --ref v5.2.0 && codex plugin add ponytail@ponytail`<br>Claude: `/plugin marketplace add DietrichGebert/ponytail` → `/plugin install ponytail@ponytail` |
| **[Z.A.E.B.A.L.](https://github.com/howdeploy/Z.A.E.B.A.L)** | Обязательный skill + hook | Честный самоаудит агента при критике/ругани: находит неверное убеждение вместо оправданий | `git clone https://github.com/howdeploy/Z.A.E.B.A.L.git ~/tools/Z.A.E.B.A.L` ([инструкция](docs/ZAEBAL.md)) |
| **[Context7](https://github.com/upstash/context7)** | MCP + skill | Свежая документация библиотек и SDK под точную версию из `package-lock` / `Cargo.lock` | См. [global-config/mcp.example.toml](global-config/mcp.example.toml) и [docs/INSTALL.md](docs/INSTALL.md) |
| **[RTK](https://github.com/rtk-ai/rtk)** | CLI | Сжимает шумный вывод `git`, `pytest`, `npm build` для экономии контекста | Собрать/поставить из репо → `rtk init -g --codex` |
| **[Graphify (`graphifyy`)](https://github.com/Graphify-Labs/graphify)** | CLI + skill | Граф кода и документации проекта (`query`, `path`, `explain`, `update`) без чтения всего репо глазами | `uv tool install graphifyy && graphify install --platform codex` (или `claude` / `antigravity`) |

---

## 3. UI, фронтенд-вкус и дизайн-инженерия

| Инструмент и репозиторий | Тип | Зачем нужен | Как поставить |
|---|---|---|---|
| **[Impeccable](https://github.com/pbakaus/impeccable)** · [docs](https://impeccable.style/docs/) | Проектный skill + CLI | Архитектура интерфейса, визуальная иерархия, UX, адаптив, анти-шаблонность | Ставится в проект автоматически через `stack-start` или `npx impeccable@latest install` |
| **[Refero (`refero-design`)](https://github.com/referodesign/refero_skill)** · [MCP](https://refero.design/mcp) | MCP + skill | Поиск референсов по реальным продуктовым экранам и флоу перед версткой (живой поиск — платный тариф, методология скилла работает и бесплатно) | `npx skills@latest add referodesign/refero_skill` + MCP `https://api.refero.design/mcp` |
| **[Emil Design Engineering](https://github.com/emilkowalski/skills)** | Skill (`emil-design-eng`) | Философия Emil Kowalski: микровзаимодействия, физика анимаций, отклик UI | `npx skills@latest add emilkowalski/skills` |
| **[21st.dev Registry](https://github.com/21st-dev/21st)** | Skill / MCP | Командная библиотека готовых React/UI-компонентов | По документации `21st.dev` |

---

## 4. Управление проектами, архитектура и знания (опционально по задачам)

| Инструмент и репозиторий | Тип | Зачем нужен | Как поставить |
|---|---|---|---|
| **[GSD Core](https://github.com/open-gsd/gsd-core)** | CLI + skills + agents | Опциональный тяжёлый конвейер ведения фаз в `.planning/` (`gsd-new-project`, `gsd-next`, `gsd-code-review`) для больших долгих проектов | `npx @opengsd/gsd-core@latest --codex --global` (и `--claude --global`) |
| **[Matt Pocock Skills (`grill-with-docs`, `domain-modeling`)](https://github.com/mattpocock/skills)** | Skills | Глубокое интервью по плану с проверкой кода (`grill-with-docs`) и доменное моделирование | `npx skills@latest add mattpocock/skills` |
| **[ObsidianDataWeave](https://github.com/howdeploy/ObsidianDataWeave)** | Python pipeline | Долговременная память проектов в виде компилируемой LLM Wiki (Obsidian + FTS5 поиск) | `git clone https://github.com/howdeploy/ObsidianDataWeave.git ~/tools/ObsidianDataWeave` |

---

## 5. Веб-ресёрч, парсинг, презентации, видео и фан

| Инструмент и репозиторий | Зачем нужен | Установка / ссылка |
|---|---|---|
| **[Crawl4AI](https://github.com/unclecode/crawl4ai)** | Быстрый парсинг сайтов и JS-страниц в чистый Markdown / JSON без галлюцинаций | `pip install crawl4ai` / Docker MCP |
| **[Exa MCP](https://github.com/exa-labs/exa-mcp-server)** | Точный поисковый MCP по вебу, коду и статьям | Подключение в `config.toml` / `settings.json` |
| **[researcher (KISA)](https://github.com/howdeploy/kisa-stack/tree/main/skills/researcher)** | Двухрежимный ресёрч (`quick-scan` и `deep-research`) со сверкой первоисточников | Из репозитория `howdeploy/kisa-stack` |
| **[last30days](https://github.com/mvanhorn/last30days-skill)** | Срез живых обсуждений за последние 30 дней (Reddit, X, YouTube, HN, GitHub) | `git clone https://github.com/mvanhorn/last30days-skill.git` |
| **[Remotion](https://github.com/remotion-dev/remotion)** | Программная генерация рекламных и продуктовых видеороликов на React | Внутри конкретного видеопроекта (`npx create-video@latest`) |
| **[TypeSafe AI (`typesafe-ai`)](https://typesafe.ai)** | Типизированные вероятностные проверки смысла (Jev / System One) в коде | По документации `typesafe.ai` |
| **[MTGA](https://github.com/howdeploy/MTGA)** *(по желанию, по умолчанию выключен)* | Шуточный переключатель стиля ответов в чате (`$mtga on ru` / `$mtga off`), не влияющий на код | `git clone https://github.com/howdeploy/MTGA.git ~/tools/MTGA` |

> **Чего намеренно НЕТ в стеке:** `gstack` (удалён из-за раздувания контекста), `Pencil` и `Agentation` (выключены в пользу прямого headless-браузера / Chrome DevTools MCP и чистых проверок).
