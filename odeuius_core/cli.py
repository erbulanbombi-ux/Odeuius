from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from .agent import OdeuiusAgent
from .config import Settings
from .memory import SessionMemory


def _approve(prompt: str) -> bool:
    return input(f"[approval] {prompt} [y/N] ").strip().lower() in {"y", "yes", "да"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Odeuius local coding agent")
    parser.add_argument("message", nargs="?", help="Send one message and exit")
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--session", default="default")
    parser.add_argument("--allow-commands", action="store_true")
    parser.add_argument("--check-config", action="store_true")
    args = parser.parse_args()
    settings = Settings.from_environment(args.workspace, allow_commands=args.allow_commands)
    if args.check_config:
        print(f"workspace: {settings.workspace}\nmodel: {settings.model}\nbase_url: {settings.base_url}\napi_key: {'configured' if settings.api_key else 'missing'}")
        return 0
    session = args.session
    agent = OdeuiusAgent(settings, session=session, approve=_approve)
    try:
        if args.message:
            print(agent.ask(args.message))
            return 0
        print("Odeuius. Type /exit to quit. Writes and commands require approval.")
        while True:
            try:
                message = input("you> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            if message in {"/exit", "/quit"}:
                return 0
            if message.startswith("/"):
                command, _, value = message.partition(" ")
                if command == "/new":
                    session = value.strip() or datetime.now().strftime("session-%Y%m%d-%H%M%S")
                    agent = OdeuiusAgent(settings, session=session, approve=_approve)
                    print(f"Started session: {session}")
                    continue
                if command == "/reset":
                    agent.memory.clear()
                    print(f"Reset session: {session}")
                    continue
                if command == "/sessions":
                    sessions = SessionMemory.list_sessions(settings.state_dir)
                    print("\n".join(sessions) if sessions else "No saved sessions.")
                    continue
                if command == "/history":
                    records = agent.memory.search(value) if value.strip() else agent.memory.load()
                    for record in records:
                        role = record.get("role", "unknown")
                        content = record.get("content", "")
                        if content:
                            print(f"[{role}] {content}")
                    continue
            if message:
                print(f"odeuius> {agent.ask(message)}")
    except RuntimeError as error:
        print(f"error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
