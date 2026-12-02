# Обновление со старой версии стека

Для тех, у кого уже стоит старый `codex-stack` (с `gstack`, старым `AGENTS.md` или `~/tools` внутри `~/Documents`). Что изменилось — в [CHANGELOG.md](../CHANGELOG.md).

Напишите агенту в Codex / Claude Code / Antigravity:

> Обнови мой стек по https://github.com/mrcertis/mrcertis-stack/blob/main/docs/UPGRADE.md. Перед каждым удалением покажи список и спроси меня.

## Правила для агента

- Шаг за шагом: резервная копия → изменение → проверка.
- Ничего не удаляй без явного «да» владельца; удаление — перенос в Корзину (`trash`), не `rm`.
- Не печатай ключи и полные конфиги; не трогай `PROJECTS.md` и проекты пользователя без отдельного разрешения.

## 1. Инвентаризация и резервная копия

Проверь и покажи владельцу:
- `~/.codex/AGENTS.md`, `config.toml`, `hooks.json`, `PROJECTS.md`;
- `~/.claude/CLAUDE.md`, `~/.claude/settings.json` (если есть Claude Code);
- `~/.gemini/antigravity-cli/settings.json` и `~/.gemini/config/plugins/` (если есть Antigravity);
- остатки `gstack` (`~/.claude/skills/gstack`, `~/.codex/skills/gstack*`, `~/.gstack`);
- не лежит ли `tools` внутри iCloud (`~/Documents` или `~/Desktop`).

Сохрани копии конфигов в приватную папку бэкапов (`chmod 700`) вне iCloud.

## 2. Удаление `gstack` (если остался)

1. Покажи владельцу найденные каталоги `gstack` и их размер (`du -sh`).
2. После «да» перенеси в Корзину (или запусти `bin/gstack-uninstall`, если владелец выбрал его явно) и убери мёртвые хуки `gstack` из `~/.codex/hooks.json` и `~/.claude/settings.json`.

## 3. Перенос `tools` из iCloud (если нужно)

Если инструменты лежат в `~/Documents` или `~/Desktop`, скопируй их в `~/tools` вне iCloud, проверь `diff -r` и после подтверждения перенеси старую папку в Корзину.

## 4. Обновление стека через `./install.sh`

Из свежего `~/tools/mrcertis-stack` выполни сухой прогон и применение:

```bash
./install.sh
./install.sh --apply
```

Установщик сам сохранит бэкап, заменит глобальные правила, разложит 4 тонких агента, встроенные скиллы (`stack-start`, `researcher`, `carbon-architect`) и доставит недостающие инструменты из [plugins.json](../plugins.json). Опциональные (`GSD Core`, `Refero`, `SL UI Library`) ставятся флагом `--with-optional`.

## 5. Проверка и отчёт

Открой новую сессию и пройди [VERIFY.md](VERIFY.md). В отчёте укажи путь к бэкапу, что реально проверено и какие шаги остались за человеком ([AFTER-INSTALL.md](AFTER-INSTALL.md)).
