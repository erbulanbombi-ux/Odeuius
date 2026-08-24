# Odeuius Agent

<p align="center">
  <a href="https://github.com/erbulanbombi-ux/Odeuius"><img src="https://img.shields.io/badge/GitHub-Odeuius-black?style=for-the-badge&logo=github" alt="GitHub"></a>
  <a href="https://github.com/erbulanbombi-ux/Odeuius/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/Telegram-Bot-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram">
  <img src="https://img.shields.io/badge/Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini">
</p>

**Odeuius** — личный автономный AI-агент с Telegram-интерфейсом, памятью SQLite и поддержкой OpenAI-совместимых моделей, включая Gemini.

---

## ✨ Возможности

| Функция | Описание |
|---------|----------|
| 🧠 **Память разговора** | Хранит историю сообщений в SQLite между сессиями |
| 🐍 **Выполнение Python** | Запускает Python код в изолированной среде с таймаутом |
| 📱 **Telegram** | Полная поддержка MarkdownV2 — жирный текст, код, списки |
| 🔄 **Retry при ошибках** | Автоматически повторяет запросы к API при сбоях |
| 🐳 **Docker** | Готов к деплою в контейнере |
| 🚀 **Railway** | Конфиг для деплоя на Railway.app |

---

## 🚀 Быстрый старт

### Требования

- Python 3.11+
- Telegram Bot Token (от [@BotFather](https://t.me/BotFather))
- Gemini API Key (от [Google AI Studio](https://aistudio.google.com/))

```powershell
git clone https://github.com/erbulanbombi-ux/Odeuius.git
cd Odeuius
.\setup.ps1
```

Заполни корневой `.env`:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
ALLOWED_USER_ID=your_telegram_user_id
OPENAI_API_KEY=your_gemini_api_key
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
MODEL_NAME=gemini-2.0-flash
```

Узнать Telegram ID можно через [@userinfobot](https://t.me/userinfobot). Запусти бота:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-telegram-background.ps1
```

Остановить его:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\stop-telegram-background.ps1
```

Для запуска CLI-агента:

```powershell
.venv\Scripts\python.exe run_agent.py
```

## Docker

```bash
docker compose run --rm odeuius --check-config
docker compose run --rm -it odeuius
```

## Railway

1. Создай проект на [Railway](https://railway.com/).
2. Подключи [репозиторий Odeuius](https://github.com/erbulanbombi-ux/Odeuius).
3. Укажи Root Directory: `/my-hermes-agent`.
4. Railway использует [Dockerfile](my-hermes-agent/Dockerfile) и [railway.json](my-hermes-agent/railway.json).
5. Добавь `TELEGRAM_BOT_TOKEN`, `ALLOWED_USER_ID`, `OPENAI_API_KEY`, `OPENAI_BASE_URL` и `MODEL_NAME` в Variables.

## Команды бота

| Команда | Описание |
| --- | --- |
| `/start` | Запустить бота |
| `/reset` | Очистить историю разговора |

## Структура

- [my-hermes-agent/bot.py](my-hermes-agent/bot.py) — точка входа Telegram-бота.
- [my-hermes-agent/config.py](my-hermes-agent/config.py) — конфигурация.
- [my-hermes-agent/adapters/telegram_bot.py](my-hermes-agent/adapters/telegram_bot.py) — Telegram-адаптер.
- [my-hermes-agent/core/agent.py](my-hermes-agent/core/agent.py) — цикл агента.
- [my-hermes-agent/core/llm_provider.py](my-hermes-agent/core/llm_provider.py) — LLM-провайдер.
- [my-hermes-agent/memory/db.py](my-hermes-agent/memory/db.py) — SQLite-память.
- [my-hermes-agent/skills/execute_code.py](my-hermes-agent/skills/execute_code.py) — выполнение Python.
- [Dockerfile](Dockerfile) — контейнер CLI-агента.
- [tests/test_core.py](tests/test_core.py) — тесты ядра.

## Проверки

```bash
python -m unittest discover -s tests -v
python -m compileall -q odeuius_core my-hermes-agent run_agent.py
```

## Лицензия

MIT — см. [LICENSE](LICENSE).
