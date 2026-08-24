# Odeuius Agent

<p align="center">
  <a href="https://github.com/erbulanbombi-ux/Odeuius"><img src="https://img.shields.io/badge/GitHub-Odeuius-black?style=for-the-badge&logo=github" alt="GitHub"></a>
  <a href="https://github.com/erbulanbombi-ux/Odeuius/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/Telegram-Bot-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram">
  <img src="https://img.shields.io/badge/OpenAI-API-412991?style=for-the-badge&logo=openai&logoColor=white" alt="OpenAI API">
</p>

**Odeuius** is a personal autonomous AI agent with a Telegram interface, SQLite memory, and OpenAI API support.

The project receives messages through Telegram, passes them to the agent, and stores conversation history locally. Sensitive actions can require user approval.

## How It Works

```mermaid
flowchart LR
  U[User] --> T[Telegram Bot]
  T --> A[Odeuius Agent]
  A --> L[OpenAI API]
  A --> M[(SQLite Memory)]
  A --> X[Python Tool]
  X --> A
  L --> A
  A --> T
```

### Example Conversation

```text
User: What is the weather today?
Odeuius: To answer accurately, connect a web tool or provide a data source.

User: Run Python: print(2 + 2)
Odeuius: 4
```

---

## Features

| Feature | Description |
|---------|----------|
| 🧠 **Conversation memory** | Stores message history in SQLite between sessions |
| 🐍 **Python execution** | Runs Python code with a timeout |
| 📱 **Telegram** | Telegram bot interface with formatted responses |
| 🔄 **Retry on errors** | Retries failed LLM API requests automatically |
| 🐳 **Docker** | Ready for container deployment |
| 🚀 **Railway** | Includes Railway deployment configuration |

---

## Quick Start

### Requirements

- Python 3.11+
- Telegram Bot Token from [@BotFather](https://t.me/BotFather)
- OpenAI API Key from [OpenAI Platform](https://platform.openai.com/api-keys)

```powershell
git clone https://github.com/erbulanbombi-ux/Odeuius.git
cd Odeuius
.\setup.ps1
```

Create the root `.env` file:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
ALLOWED_USER_ID=your_telegram_user_id
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o-mini
```

Get your Telegram ID from [@userinfobot](https://t.me/userinfobot). Start the bot:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-telegram-background.ps1
```

Stop the bot:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\stop-telegram-background.ps1
```

To run the CLI agent:

```powershell
.venv\Scripts\python.exe run_agent.py
```

## Docker

```bash
docker compose run --rm odeuius --check-config
docker compose run --rm -it odeuius
```

## Railway

1. Create a project on [Railway](https://railway.com/).
2. Connect the [Odeuius repository](https://github.com/erbulanbombi-ux/Odeuius).
3. Set the Root Directory to `/my-hermes-agent`.
4. Railway uses the [Dockerfile](my-hermes-agent/Dockerfile) and [railway.json](my-hermes-agent/railway.json).
5. Add `TELEGRAM_BOT_TOKEN`, `ALLOWED_USER_ID`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `MODEL_NAME` to Variables.

## Bot Commands

| Command | Description |
| --- | --- |
| `/start` | Start the bot |
| `/reset` | Clear conversation history |

## Project Structure

- [my-hermes-agent/bot.py](my-hermes-agent/bot.py) — Telegram bot entry point.
- [my-hermes-agent/config.py](my-hermes-agent/config.py) — environment configuration.
- [my-hermes-agent/adapters/telegram_bot.py](my-hermes-agent/adapters/telegram_bot.py) — Telegram adapter.
- [my-hermes-agent/core/agent.py](my-hermes-agent/core/agent.py) — agent loop.
- [my-hermes-agent/core/llm_provider.py](my-hermes-agent/core/llm_provider.py) — LLM provider.
- [my-hermes-agent/memory/db.py](my-hermes-agent/memory/db.py) — SQLite memory.
- [my-hermes-agent/skills/execute_code.py](my-hermes-agent/skills/execute_code.py) — Python execution tool.
- [Dockerfile](Dockerfile) — CLI agent container.
- [tests/test_core.py](tests/test_core.py) — core tests.

## Checks

```bash
python -m unittest discover -s tests -v
python -m compileall -q odeuius_core my-hermes-agent run_agent.py
```

## License

MIT — see [LICENSE](LICENSE).
