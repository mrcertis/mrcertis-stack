# Инструкция по установке для агента (`mrcertis-stack`)

[🇬🇧 **English (Canonical)**](AGENT-SETUP.md) · 🇷🇺 **Русская версия**

Выполняй эту инструкцию **только по явному запросу владельца**. Цель — аккуратно установить `mrcertis-stack` «под ключ» во всех установленных у пользователя средах (**Codex**, **Claude Code**, **Antigravity**), сохранив приватный бэкап всех прежних конфигов и проверив результат.

---

## 1. Осмотри окружение (сначала только чтение)

1. Проверь ОС (`macOS` / `Linux` / `WSL`) и какие среды реально стоят у пользователя:
   - **Codex** (`~/.codex`, `codex --version`)
   - **Claude Code** (`~/.claude`, `claude --version`)
   - **Antigravity** (`~/.gemini/antigravity-cli` или `~/.gemini/config`, `agy --version`)
2. Проверь утилиты: `git`, `node` (**>= 22.19.0** для `REA`), `python3` (3.9+, 3.11+ рекомендуется), `uv`, `rg`, `trash`.
3. Выбери путь инструментов **строго вне iCloud / облачных папок** (не используй `~/Documents` и `~/Desktop` на macOS): по умолчанию `~/tools` (репозиторий клонируется в `~/tools/mrcertis-stack`).
4. Никогда не выводи в чат API-ключи, токены и содержимое приватных конфигов; не сканируй `~/.codex/PROJECTS.md`.
5. Если найдена старая версия (`codex-stack`, `gstack` или папки в `~/Documents`) — сверься с [UPGRADE.md](UPGRADE.md) и спроси перед переносом в Корзину.

---

## 2. Коротко согласуй план («ок»)

Перед записью любых файлов покажи пользователю простыми словами:
- Какие среды найдены (`Codex`, `Claude Code`, `Antigravity`);
- Что поставится по умолчанию через `./install.sh --apply`: конфиги, 4 тонких агента, хуки, встроенные скиллы (`stack-start`, `carbon-architect`, `researcher`) и базовый набор из [plugins.json](../plugins.json) (`Ponytail`, `Z.A.E.B.A.L.`, `RTK`, `Graphify`, `Context7`, `Choirboy Prompt`, `Crawl4AI`, `Exa/Tavily MCP`, `REA`, `Craft Anything`, `grill-with-docs` + `domain-modeling`);
- Нужны ли опциональные инструменты (`--with-optional`): `GSD Core` (для больших проектов), `Refero`, `SL UI Library`.

Начинай установку только после явного **«ок»**.

---

## 3. Запусти единый установщик (Dry-Run → Apply)

Из `~/tools/mrcertis-stack` сначала выполни безопасный сухой прогон, покажи список, затем примени:

```bash
./install.sh
./install.sh --apply
```

*(Для установки опциональных пакетов добавь `--with-optional`; для выборочной установки — `--only ponytail,craft-anything` или `--skip ...`.)*

Что делает `./install.sh --apply` автоматически:
- Сохраняет приватные бэкапы (`0700`) в `~/.codex/stack-backups/<timestamp>/`;
- Раскладывает единое английское ядро `AGENTS.md`, хук `stack-context.py`, встроенные скиллы (`stack-start`, `researcher`, `carbon-architect`), 4 тонких агента для Codex и Claude Code, плагин Antigravity (`<24 KB` чанки правил, отчёт стоимости `agy-usage-report.py`) и дефолт `"Gemini 4 Neon (Medium)"` в `~/.gemini/antigravity-cli/settings.json`;
- Устанавливает базовые плагины/CLI/MCP из [plugins.json](../plugins.json) с проверкой `SHA256` + `codesign` для `craft-anything-cli` и без запуска лишних авто-хуков `Choirboy Prompt`;
- Повторно синхронизирует канонический `AGENTS.md` и чанки Antigravity после `rtk init`.

---

## 4. Проверь и отчитайся

1. Проверь отсутствие плейсхолдера `<TOOLS_ROOT>` в `~/.codex/AGENTS.md`.
2. Прогони smoke-тест хука `stack-context.py`, `craft-anything-cli --version` и `agy-usage-report.py --selftest` (если стоит Antigravity).
3. В финальном отчёте укажи путь к бэкапу, что реально проверено и какие шаги остались за человеком ([AFTER-INSTALL.md](AFTER-INSTALL.md): подтвердить доверие к хукам в `/hooks`, задать переменные окружения `EXA_API_KEY`, `TAVILY_API_KEY`, `CONTEXT7_API_KEY` или войти через OAuth).
