# Odeuius core architecture

`odeuius_core` is an independent, minimal agent runtime.

- `config.py`: explicit environment configuration.
- `provider.py`: OpenAI-compatible Chat Completions client.
- `memory.py`: local append-only JSONL sessions in `.odeuius/sessions/`.
- `tools.py`: workspace-confined tools; writes and commands require an approval prompt.
- `agent.py`: tool-calling loop with a bounded iteration count.
- `cli.py`: interactive and one-shot CLI.

## Local setup

Create `.env` in the repository root:

```env
ODEUIUS_API_KEY=your-api-key
ODEUIUS_MODEL=gpt-4o-mini
# Optional for OpenAI-compatible providers:
# ODEUIUS_BASE_URL=https://api.openai.com/v1
```

The CLI loads `.env` automatically and never overrides variables already present in the process environment. Check the configuration with `py run_agent.py --check-config`, then start a one-shot request with `py run_agent.py "help me inspect this project"` or an interactive session with `py run_agent.py`.

Writes require interactive approval. Commands are disabled by default; enable them explicitly with `--allow-commands`.
