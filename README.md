# MrCertis Stack (`mrcertis-stack`)

🇷🇺 **Русский** · [🇬🇧 **English**](README.en.md)

Готовый боевой стек глобальных правил, тонких ролевых субагентов, анти-имитационных замков и отборных скиллов сразу для **трёх сред AI-разработки**: **Codex**, **Claude Code** и **Antigravity (Gemini 4)**.

> **Коротко, что даёт ребятам:** агент перестаёт забивать себе голову простынями логов, строит архитектуру и планы всегда на **самой умной модели** (`Carbon` / `Fable 5.2` / `Astra`), отдаёт кодинг быстрым рабочим моделям по коротким **«Договорам Sky»** (в 2–3 раза дешевле и быстрее), не смеет подделывать тесты или пайплайны (**4 замка «Анти-имитация»**) и сам считает точную стоимость каждой задачи в `$`.

📖 **Сначала прочитай понятную записку (без заумных слов):** [Пояснительная записка для команды](docs/EXPLAINER.md) · [Полный каталог глобальных скиллов со ссылками](plugins.md).

---

## Быстрый старт (в 1 сообщение своему агенту)

1. Убедись, что стоят `git`, `node` (`22.19+` / `24.11+` / `26+`), `python3` (3.9+, 3.11+ рекомендуется), `uv` и хотя бы одна из сред: **Codex**, **Claude Code** или **Antigravity**.
2. Вариант А — **под ключ в 1 команду** из склонированного репозитория:

```bash
git clone https://github.com/mrcertis/mrcertis-stack.git ~/tools/mrcertis-stack
cd ~/tools/mrcertis-stack
./install.sh          # безопасный просмотр (dry-run)
./install.sh --apply  # установка конфигов, агентов, хуков и базового набора плагинов
```

*(Добавить опциональные `GSD Core`, `Refero`, `SL UI Library`: `./install.sh --apply --with-optional`.)*

3. Вариант Б — **в 1 сообщение своему агенту**:

```text
Установи и настрой мне стек https://github.com/mrcertis/mrcertis-stack: прочитай docs/AGENT-SETUP.md в репозитории, сохрани бэкап моих текущих настроек, запусти ./install.sh --apply для моих сред (Codex / Claude Code / Antigravity) и проверь результат.
```

Агент сам склонирует репозиторий в `~/tools/mrcertis-stack` (вне iCloud!), сделает приватный бэкап старых правил, разложит шаблоны, тонких ролевых агентов, хуки, встроенные скиллы (`stack-start`, `carbon-architect`, `researcher`) и поставит базовый набор инструментов из [plugins.json](plugins.json) / [plugins.md](plugins.md).

- **Инструкция для твоего агента:** [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md) ([на русском](docs/AGENT-SETUP.ru.md))
- **Ручная установка по шагам:** [docs/INSTALL.md](docs/INSTALL.md) · **Что сделать 1 раз после установки:** [docs/AFTER-INSTALL.md](docs/AFTER-INSTALL.md)
- **Шпаргалка на каждый день:** [docs/USAGE.md](docs/USAGE.md) · **Обновление со старого `codex-stack`:** [docs/UPGRADE.md](docs/UPGRADE.md)

---

## Четыре кита стека (версия 2.0 — декабрь 2026)

1. **Тонкий оркестратор (главный чат — прораб, а не грузчик):**
   Главный чат держит диалог и план, но не читает сам гигабайты логов и дампов. Разведка уходит лёгким read-only скаутам (возвращают пути и выжимку до 15 строк), а проверки сводятся в единый `gate`-скрипт с хвостом ошибки до **2 КБ**.
2. **Лестница моделей (топ-мозг на плане и приёмке, рабочая лошадка на коде):**
   - **Antigravity:** по умолчанию установщик ставит **`Gemini 4 Neon (Medium)`** (`~/.gemini/antigravity-cli/settings.json`), вся разведка **всегда** летит на дешёвый `Model="flash"` (`Hydrogen`, `$1.50/1M`; ярлык `"pro"` для экономии запрещён!), а скилл [`carbon-architect`](skills/carbon-architect/SKILL.md) держит обязательную двустороннюю лестницу через `swarm` + `kill`: на `Neon` сам поднимает **`Gemini 4 Carbon (High)`** на плане и финальной приёмке, а если главный чат на `Carbon` — обязательно отдаёт кодинг (>15 строк или >1 файла) в `neon-implementer` (`gemini-4-neon-medium`). Отчёт `agy-usage-report.py` считает в том числе всех воркеров `swarm`.
   - **Claude Code:** агент `planner` строит планы на **`Fable 5.2 (high)`**, код в изолированном worktree пишет тонкий `implementer` (`Opus 5.5 medium` без 30 КБ балласта скиллов), разведку ведёт `scout` (`Sonnet 5.5`), финальный дифф проверяет `reviewer` (`Opus 5.5 high`).
   - **Codex:** `planner` и `reviewer` работают на **`GPT-6.2-Astra (high)`**, `implementer` — на **`GPT-6.2-Sol`**, `scout` — на **`GPT-Reserve`**.
3. **Договор задачи Sky (без установки сырого бинарника `sky-rs`):**
   Каждая независимая задача отдаётся свежему воркеру короткой карточкой на 20–30 строк (`Goal`, `Known Facts`, `Allowed Reads`, точный список файлов `Write Scope`, команды проверок `C1..Cn` и правило: *«не ясно — стоп и 1 строка вопроса, не гадай»*). Работает сразу в любом проекте и новом репозитории **даже без запуска GSD** (GSD остаётся опциональным для больших проектов с `.planning/`).
4. **4 замка «Анти-имитация»:**
   Воркеру запрещено менять/ослаблять существующие тесты и ворота, запрещено писать обходные скрипты-заглушки при падении пайплайна, оркестратор сам сверяет `git diff --name-only` и физические квитанции (`run_id` / `sha256`), а финальный флагманский ревьюер целенаправленно ищет следы халтуры, `skip` и `except: pass`.

> **Почему инструкции внутри `.md` написаны на английском?**
> Файлы, которые на каждом шаге читает сама нейросеть ([global-config/AGENTS.md](global-config/AGENTS.md), агенты и `SKILL.md`), написаны на компактном английском: английский текст тратит на **35–45% меньше токенов**, чем кириллица, и жёстче соблюдается моделями. При этом первой же строкой зашито правило **отвечать тебе в чате по-русски (или на твоём языке) простыми словами (ELI5)**.

---

## Что лежит внутри репозитория

| Папка / файл | Назначение |
|---|---|
| [install.sh](install.sh) + [plugins.json](plugins.json) | Единый установщик «под ключ» (конфиги + базовый набор плагинов/CLI/MCP; dry-run по умолчанию) |
| [global-config/AGENTS.md](global-config/AGENTS.md) | Единое глобальное ядро правил (English, для минимального расхода токенов) |
| [global-config/CLAUDE.md](global-config/CLAUDE.md) + `claude-agents/` | Адаптер Claude Code + 4 тонких агента (`planner`, `implementer`, `scout`, `reviewer`) |
| `global-config/codex-agents/` | 4 тонких TOML-агента для Codex (`Astra`, `Sol`, `Reserve`) |
| `antigravity/` + [carbon-architect](skills/carbon-architect/SKILL.md) | Плагин Antigravity (`<24 KB` автонарезка правил, хуки, `swarm` на Carbon и отчёт в `$` `agy-usage-report.py`) |
| [skills/stack-start](skills/stack-start/SKILL.md) + [skills/researcher](skills/researcher/SKILL.md) | Автостарт нового проекта (чистый каркас `AGENTS.md`, `CURRENT-WORK.md`, `gate`) и веб-ресёрч (`Exa` + `Tavily` + `Crawl4AI`) |
| [plugins.md](plugins.md) / [plugins.en.md](plugins.en.md) | Каталог всех плагинов, скиллов и MCP со ссылками на GitHub |
| [docs/EXPLAINER.md](docs/EXPLAINER.md) / [EXPLAINER.en.md](docs/EXPLAINER.en.md) | Пояснительная записка простыми словами: зачем это нужно и как устроено |
| [scripts/install_config.py](scripts/install_config.py) + [install_plugins.py](scripts/install_plugins.py) | Модульные установщики конфигов и плагинов (dry-run по умолчанию + авто-бэкап `0700`) |

Лицензия материалов этого репозитория — [MIT](LICENSE); благодарность и ссылки на авторов внешних инструментов — в [NOTICE.md](NOTICE.md).
