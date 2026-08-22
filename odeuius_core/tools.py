from __future__ import annotations

import json
from pathlib import Path
import subprocess
from typing import Any, Callable


TOOL_DEFINITIONS = [
    {"type": "function", "function": {"name": "list_files", "description": "List files under a workspace-relative directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "Relative path, default ."}}, "required": []}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read a UTF-8 text file inside the workspace.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "search_text", "description": "Search UTF-8 text files inside the workspace.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}, "path": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Write a UTF-8 file in the workspace. Always requires user approval.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "run_command", "description": "Run a workspace command. Disabled unless started with --allow-commands and always requires approval.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
]


class WorkspaceTools:
    def __init__(self, root: Path, *, allow_commands: bool, approve: Callable[[str], bool]) -> None:
        self.root = root.resolve()
        self.allow_commands = allow_commands
        self.approve = approve

    def _path(self, raw_path: str) -> Path:
        candidate = (self.root / raw_path).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise ValueError("Path must stay inside the workspace")
        return candidate

    def call(self, name: str, arguments: dict[str, Any]) -> str:
        try:
            result = getattr(self, f"_{name}")(**arguments)
            return json.dumps({"ok": True, "result": result}, ensure_ascii=False)
        except (AttributeError, OSError, ValueError, TypeError) as error:
            return json.dumps({"ok": False, "error": str(error)}, ensure_ascii=False)

    def _list_files(self, path: str = ".") -> list[str]:
        target = self._path(path)
        if not target.is_dir():
            raise ValueError("Path is not a directory")
        return [str(item.relative_to(self.root)) for item in sorted(target.rglob("*")) if item.is_file()][:300]

    def _read_file(self, path: str) -> str:
        target = self._path(path)
        if target.stat().st_size > 200_000:
            raise ValueError("Refusing to read files larger than 200 KB")
        return target.read_text(encoding="utf-8")

    def _search_text(self, query: str, path: str = ".") -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for file_path in self._path(path).rglob("*"):
            if not file_path.is_file() or file_path.stat().st_size > 200_000:
                continue
            try:
                for number, line in enumerate(file_path.read_text(encoding="utf-8").splitlines(), start=1):
                    if query.casefold() in line.casefold():
                        matches.append({"path": str(file_path.relative_to(self.root)), "line": number, "text": line[:300]})
                        if len(matches) >= 100:
                            return matches
            except UnicodeDecodeError:
                continue
        return matches

    def _write_file(self, path: str, content: str) -> str:
        target = self._path(path)
        if not self.approve(f"Write {target.relative_to(self.root)}?"):
            return "User declined the write."
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote {target.relative_to(self.root)}"

    def _run_command(self, command: str) -> dict[str, Any] | str:
        if not self.allow_commands:
            return "Commands are disabled. Restart with --allow-commands to enable them."
        if not self.approve(f"Run command in workspace: {command}"):
            return "User declined the command."
        completed = subprocess.run(command, cwd=self.root, shell=True, text=True, capture_output=True, timeout=60)
        return {"returncode": completed.returncode, "stdout": completed.stdout[-8000:], "stderr": completed.stderr[-8000:]}
