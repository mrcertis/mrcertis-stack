# Инструкция по установке для агента (`mrcertis-stack`)

[🇬🇧 **English (Canonical)**](AGENT-SETUP.md) · 🇷🇺 **Русская версия**

Выполняй эту инструкцию **только по явному запросу владельца**. Цель — аккуратно настроить `mrcertis-stack` во всех установленных у пользователя средах (**Codex**, **Claude Code**, **Antigravity**), сохранив приватный бэкап всех прежних конфигов и проверив результат.

---

## 1. Осмотри окружение (сначала только чтение)

1. Проверь ОС (`macOS` / `Linux` / `WSL`) и какие среды реально стоят у пользователя:
   - **Codex** (`~/.codex`, `codex --version`)
   - **Claude Code** (`~/.claude`, `claude --version`)
   - **Antigravity** (`~/.gemini/antigravity-cli` или `~/.gemini/config`, `agy --version`)
2. Проверь утилиты: `git`, `node` / `npm`, `python3` (желательно 3.11+), `uv`, `rg`, `trash`.
3. Выбери пути **строго вне iCloud / облачных папок** (не используй `~/Documents` и `~/Desktop` на macOS):
   - Папка инструментов: `~/tools` (склонируй туда этот репозиторий в `~/tools/mrcertis-stack`)
   - Папка общей базы знаний (если нужна): `~/Knowledge/LLM Wiki`
4. Никогда не выводи в чат API-ключи, токены и содержимое приватных конфигов; не сканируй `~/.codex/PROJECTS.md`.
5. Если найдена старая версия (`codex-stack`, `gstack` или папки в `~/Documents`) — сверься с [UPGRADE.md](UPGRADE.md) и спроси перед переносом в Корзину.

---

## 2. Коротко согласуй план («ок»)

Перед записью любых файлов покажи пользователю простыми словами:
- Какие среды найдены (`Codex`, `Claude Code`, `Antigravity`);
- Куда встанут файлы (`~/tools`, `~/Knowledge/LLM Wiki`, папки сред);
- Какие внешние инструменты из [plugins.md](../plugins.md) (`Ponytail`, `Z.A.E.B.A.L.`, `Context7`, `Emil`, `Graphify`, `RTK`, опциональный `GSD Core`) ещё не стоят и ставить ли их сейчас.

Начинай установку только после явного **«ок»**.

---

## 3. Запусти установщик конфигов (Dry-Run → Apply)

Из `~/tools/mrcertis-stack` сначала запусти холостой прогон без `--apply`, покажи список, затем примени с `--apply` для найденных сред:

```bash
python3 scripts/install_config.py \
  --codex-home "$HOME/.codex" \
  --tools-root "$HOME/tools" \
  --wiki-root "$HOME/Knowledge/LLM Wiki" \
  --claude-home "$HOME/.claude" \
  --antigravity-home "$HOME/.gemini" \
  --apply
```

*(Убери `--claude-home` или `--antigravity-home`, если эта среда у пользователя не установлена).*

Что сделает скрипт автоматически:
- Сохранит приватный бэкап с правами `0700` в `~/.codex/stack-backups/<timestamp>/`;
- Поставит английское ядро `AGENTS.md` (подставив реальные пути и сохранив блок `MTGA`, если он был), хук `stack-context.py`, скилл `stack-start` и 4 тонких агента Codex (`planner`, `implementer`, `scout`, `reviewer`);
- В Claude Code подключит `@~/.codex/AGENTS.md` в `~/.claude/CLAUDE.md` и поставит 4 тонких агента (`~/.claude/agents/*.md` без 30 КБ балласта скиллов);
- В Antigravity поставит плагин `~/.gemini/config/plugins/mrcertis-stack/` (нарезка правил `<24 KB`, хуки, скилл `carbon-architect` с двусторонней `swarm`-лестницей `Neon ↔ Carbon` и отчёт стоимости `agy-usage-report.py` с учётом воркеров `swarm`) и пропишет дефолтную модель `"Gemini 4 Neon (Medium)"` в `~/.gemini/antigravity-cli/settings.json` с сохранением всех остальных ключей и бэкапом.

---

## 4. Доставь выбранные глобальные скиллы и плагины

По списку, который одобрил пользователь, установи внешние пакеты по командам из [plugins.md](../plugins.md) и [INSTALL.md](INSTALL.md):
- **Ponytail (`v5.2.0+`)** + напоминание подтвердить доверие к хукам в `/hooks`;
- **Z.A.E.B.A.L.** в `~/tools/Z.A.E.B.A.L` и `~/.zaebal/` ([ZAEBAL.md](ZAEBAL.md));
- **Context7 MCP** из [mcp.example.toml](../global-config/mcp.example.toml) (вход через `codex mcp login context7` или ключ окружения делает сам владелец);
- По выбору: `emil-design-eng`, `graphifyy`, `rtk`, `refero-design`, опциональный `gsd-core`. `MTGA` по умолчанию оставляй выключенным; `gstack`, `Pencil` и `Agentation` не устанавливай.

---

## 5. Проверь и отчитайся

Проверь отсутствие плейсхолдеров `<WIKI_ROOT>` в `~/.codex/AGENTS.md`, прогони smoke-тест хука `stack-context.py` и `agy-usage-report.py --selftest` (если стоит Antigravity). В финальном отчёте укажи путь к бэкапу, что реально проверено и какие шаги остались за человеком ([AFTER-INSTALL.md](AFTER-INSTALL.md)).
