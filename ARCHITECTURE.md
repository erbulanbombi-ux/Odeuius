# Odeuius core architecture

`odeuius_core` is an independent, minimal agent runtime.

- `config.py`: explicit environment configuration.
- `provider.py`: OpenAI-compatible Chat Completions client.
- `memory.py`: local append-only JSONL sessions in `.odeuius/sessions/`.
- `tools.py`: workspace-confined tools; writes and commands require an approval prompt.
- `agent.py`: tool-calling loop with a bounded iteration count.
- `cli.py`: interactive and one-shot CLI.

Run a configuration check with `python run_agent.py --check-config`. Set `ODEUIUS_API_KEY` and then run `python run_agent.py "help me inspect this project"`.
