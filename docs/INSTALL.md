# Полная установка (`mrcertis-stack`)

Команды ниже — для macOS/Linux или WSL. Требуются `git`, **Node.js `22.19+` / `24.11+` / `26+`** (нужно для `REA` и `SL UI Library`), `python3` (3.9+, 3.11+ рекомендуется), `uv` и хотя бы одна среда: **Codex**, **Claude Code** или **Antigravity**.

> **Важно:** держите `~/tools` **вне iCloud** (не в `~/Documents` и не на `~/Desktop`), иначе облачная синхронизация ломает git-репозитории и выгружает файлы в облако.

---

## 1. Установка «под ключ» в одну команду (рекомендуется)

```bash
git clone https://github.com/mrcertis/mrcertis-stack.git ~/tools/mrcertis-stack
cd ~/tools/mrcertis-stack

# 1. Безопасный просмотр (ничего не меняет на диске):
./install.sh

# 2. Установка конфигов, агентов, хуков и обязательного ядра плагинов:
./install.sh --apply
```

Дополнительные флаги `./install.sh`:
- `--with-optional` — также поставить опциональные `GSD Core`, `Refero`, `SL UI Library`;
- `--configs-only` / `--plugins-only` — поставить только конфиги или только плагины;
- `--only ponytail,craft-anything` / `--skip rtk` — выборочная установка по ID из [plugins.json](../plugins.json);
- `--with-crawl4ai-browser` — также скачать headless Chromium (~300 МБ) командой `crawl4ai-setup`.

Перед любой записью установщик создаёт приватный бэкап (`chmod 700`) в `~/.codex/stack-backups/<timestamp>/`.

---

## 2. Настройка API-ключей и MCP после `./install.sh --apply`

Шаблоны MCP лежат в:
- Codex: [global-config/mcp.example.toml](../global-config/mcp.example.toml)
- Claude Code: [global-config/mcp.claude.example.json](../global-config/mcp.claude.example.json)
- Antigravity: [global-config/mcp.antigravity.example.json](../global-config/mcp.antigravity.example.json)

Никогда не вставляйте реальные ключи в публичные файлы, git или чат — передавайте их только через переменные окружения (`~/.zshrc` / `~/.bashrc` или системное окружение).

### Exa и Tavily MCP (для встроенного скилла `researcher`)

1. Получите бесплатный/рабочий API-ключ на [dashboard.exa.ai](https://dashboard.exa.ai/) и [app.tavily.com](https://app.tavily.com/).
2. Добавьте переменные в `~/.zshrc` (или `~/.bashrc`):

```bash
export EXA_API_KEY="ваш-ключ-exa"
export TAVILY_API_KEY="ваш-ключ-tavily"
```

3. Перезапустите терминал/приложение и сделайте короткий живой запрос через `researcher` (*«быстро посмотри тему ...»*), чтобы убедиться, что оба MCP отвечают.
4. Для чтения JS-тяжёлых страниц `researcher` использует **Crawl4AI** (`crwl <url> -o markdown`). Если нужен локальный Chromium, выполните один раз `crawl4ai-setup`.

### Context7 MCP

Выберите **один** вариант:
- **OAuth (проще всего в Codex):** `codex mcp login context7` (браузерный вход делает владелец).
- **API key:** задайте `export CONTEXT7_API_KEY="..."` и раскомментируйте `bearer_token_env_var = "CONTEXT7_API_KEY"` в `~/.codex/config.toml`.

### Craft Anything (`v0.6.1`) и REA (`rea-agents@6.5.0`)

- **`craft-anything-cli`** ставится в `~/.local/bin/craft-anything-cli` с автоматической проверкой `SHA256` и `codesign` (на macOS). Убедитесь, что `~/.local/bin` есть в `PATH`:
  ```bash
  export PATH="$HOME/.local/bin:$PATH"
  craft-anything-cli --version
  craft-anything-cli doctor
  ```
- **REA** работает через `npx -y rea-agents@6.5.0 mcp` и требует **Node >= 22.19.0** (`node --version`).

### Ponytail, Z.A.E.B.A.L., RTK, Graphify, Choirboy Prompt, Matt Pocock

- **Ponytail:** в Codex откройте `/hooks` и подтвердите доверие. В Claude Code выполните `/plugin marketplace add DietrichGebert/ponytail` → `/plugin install ponytail@ponytail`.
- **Z.A.E.B.A.L.:** подробная проверка хука `UserPromptSubmit` — в [ZAEBAL.md](ZAEBAL.md).
- **RTK:** не конфликтует со Sky-проверками (для сырого вывода используется обычная команда или `rtk proxy <cmd>`). Проверка: `rtk git status && rtk gain`.
- **Graphify:** запускается только по явному запросу в конкретном проекте (`graphify query ...`), никогда на `$HOME`.
- **Choirboy Prompt:** клонируется в `~/tools/choirboy-prompt` **без** запуска его `install.sh` — используется строго по запросу, без авто-хуков.
- **Matt Pocock:** ставятся **только** `grill-with-docs` (глубокий опросник с проверкой кода) и `domain-modeling`.

---

## 3. Опциональные инструменты (`--with-optional`)

- **GSD Core** — тяжёлый конвейер ведения фаз в `.planning/`. **Пригодится для больших, долгих проектов**; для повседневных задач достаточно базового стека. Установка: `npx @opengsd/gsd-core@latest --codex --global` (и `--claude --global`).
- **Refero** — рекомендуем дополнительно (не обязательно) для поиска реальных UI-референсов и флоу (живой поиск требует платный тариф).
- **SL UI Library** — рекомендация для фронтенд-проектов, когда нужна интеграция реального исходного кода компонентов ([SLtowl/sl-ui-library](https://github.com/SLtowl/sl-ui-library), Node 22+).

Следующий шаг: [что сделать один раз после установки](AFTER-INSTALL.md) и [проверка](VERIFY.md).
