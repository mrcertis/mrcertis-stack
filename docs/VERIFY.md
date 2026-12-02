# Проверка установки (`VERIFY.md`)

Отмечайте отдельно: **установлено** → **обнаружено хостом** → **проверено реальным сценарием**.

| Компонент | Минимальная проверка | Что считать успехом |
|---|---|---|
| `AGENTS.md` | Новый сеанс читает разделы и реальные пути | Старый файл в backup, placeholders `<TOOLS_ROOT>` отсутствуют |
| `CLAUDE.md` (Claude Code) | Строка `@~/.codex/AGENTS.md` и 4 агента в `~/.claude/agents/` | Claude Code видит общие правила; прежнее содержимое `CLAUDE.md` сохранено |
| Antigravity plugin | `~/.gemini/config/plugins/mrcertis-stack/` + `settings.json` | Дефолт `"Gemini 4 Neon (Medium)"`, чанки правил `<24 KB`, `agy-usage-report.py --selftest` → `selftest: ok` |
| Хуки стека | `SessionStart`, `UserPromptSubmit`, `PostCompact` | Контекст первых двух событий и уведомление `PostCompact`; trust подтверждён в `/hooks` |
| `stack-start` | `prepare_project.py --project /tmp/test-proj` | Созданы `AGENTS.md`, `CURRENT-WORK.md`, исполняемый `./gate`, `.gitignore`; повторный запуск — no-op |
| `researcher` + Exa/Tavily + Crawl4AI | Короткий живой запрос по публичной теме | Получена выжимка со ссылками на реальные первоисточники |
| `Ponytail` | `codex plugin list` / `/plugin`, `/hooks` | Версия `5.2.0+`, Node запускает хуки, trust подтверждён |
| `Z.A.E.B.A.L.` | Skill + `UserPromptSubmit` hook, изолированный тест L1 | Контекст протокола; похвала не срабатывает; trust проверен |
| `RTK` | `rtk --version`, `rtk git status`, `rtk gain` | Корректный сжатый вывод, статистика работает |
| `Graphify` | `graphify --help` + граф тестового проекта | Связи с реальными файлами и строками |
| `Context7` | `resolve-library-id` и `query-docs` | Содержательный ответ из документации |
| `Choirboy Prompt` | `~/tools/choirboy-prompt` клонирован **без** авто-хуков | Досье доступны по запросу; лишние `SessionStart`/`Stop` хуки не добавлены |
| `REA` | `node --version` (`>= 22.19.0`) + MCP `rea` | MCP отвечает без ошибок версии Node |
| `Craft Anything` | `craft-anything-cli --version` и `craft-anything-cli doctor` | Бинарник в `~/.local/bin/craft-anything-cli`, `SHA256` и `codesign` пройдены |
| `Matt Pocock` | Наличие `grill-with-docs` и `domain-modeling` | Установлены **только** эти 2 скилла (без лишних пакетов) |
| Опциональные (`GSD Core`, `Refero`, `SL UI Library`) | Проверяются, только если ставили `--with-optional` | Доступны по своим командам |

## Проверка самого репозитория

```bash
python3 scripts/validate.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
git diff --check
```

Перед `push` просмотрите `git diff --stat` и список файлов. Реальные `config.toml`, `PROJECTS.md` и бэкапы всегда остаются локально. Подробности проверки секретов: [SECURITY-CHECK.md](SECURITY-CHECK.md).
