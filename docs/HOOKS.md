# Хуки MrCertis Stack

Собственные лёгкие обработчики для Codex и адаптер для Antigravity. Исходник: [stack-context.py](../hooks/stack-context.py), адаптер Antigravity: [antigravity/hooks-adapter.py](../antigravity/hooks-adapter.py).

| Событие | Результат |
|---|---|
| `SessionStart` | `hookSpecificOutput.additionalContext`: напоминание про `AGENTS.md`, тонкий оркестратор, договоры Sky, `stack-start` и `Z.A.E.B.A.L.` |
| `UserPromptSubmit` | То же напоминание, в том числе на следующем запросе после compact |
| `PostCompact` | `systemMessage`: уведомление в интерфейсе/журнале, что правила активны |

Хук не сохраняет prompt или transcript, не читает проекты и секреты, не запускает внешние команды и не ходит в сеть.

## Установка

Из корня checkout (лучше через единый [`./install.sh`](../install.sh)):

```bash
./install.sh          # dry-run
./install.sh --apply  # установка конфигов, хуков, агентов и базовых плагинов
```

Или отдельно только конфиги и хуки:

```bash
python3 scripts/install_config.py --apply
```

Скрипт:
- сохраняет приватный бэкап (`0700`) в `CODEX_HOME/stack-backups/`;
- заменяет `AGENTS.md` настроенным публичным шаблоном (`<TOOLS_ROOT>` подставляется автоматически);
- размещает обработчик в `CODEX_HOME/hooks/mrcertis-stack/stack-context.py`;
- устанавливает встроенные скиллы `stack-start` и `researcher` во все выбранные среды (и `carbon-architect` в Antigravity);
- с `--claude-home` дописывает `@~/.codex/AGENTS.md` в `CLAUDE.md` и ставит 4 тонких агента;
- добавляет свои записи в `hooks.json`, сохраняя чужие события и обработчики;
- не меняет `config.toml`, `PROJECTS.md`, авторизацию и trust.

Некорректный JSON, symlink на пути назначения и `AGENTS.override.md` останавливают установку до записи.

## Доверие и проверка

Откройте `Settings → Hooks` или `/hooks` в Codex, просмотрите команды и подтвердите доверие. Локальный smoke-test обработчика:

```bash
printf '%s' '{"hook_event_name":"SessionStart"}' | python3 hooks/stack-context.py
```

Дополнительно обязательны [Z.A.E.B.A.L.](ZAEBAL.md) и `Ponytail`.

## Откат

Отключите команды `hooks/mrcertis-stack/stack-context.py` в `/hooks` и при необходимости восстановите предыдущие файлы из приватного бэкапа по `manifest.json`.
