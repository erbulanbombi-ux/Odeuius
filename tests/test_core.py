import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from odeuius_core.agent import OdeuiusAgent
from odeuius_core.config import Settings
from odeuius_core.memory import SessionMemory
from odeuius_core.tools import WorkspaceTools


class CoreTests(unittest.TestCase):
    def test_dotenv_is_loaded_without_overriding_environment(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".env").write_text(
                "ODEUIUS_API_KEY=from-file\nODEUIUS_MODEL=local-model\n",
                encoding="utf-8",
            )
            with patch.dict(os.environ, {"ODEUIUS_API_KEY": "from-environment"}, clear=False):
                settings = Settings.from_environment(root)
            self.assertEqual(settings.api_key, "from-environment")
            self.assertEqual(settings.model, "local-model")

    def test_workspace_tools_enforce_approval_and_workspace_boundary(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "note.txt").write_text("hello", encoding="utf-8")
            tools = WorkspaceTools(root, allow_commands=False, approve=lambda _: False)
            read_result = json.loads(tools.call("read_file", {"path": "note.txt"}))
            write_result = json.loads(tools.call("write_file", {"path": "new.txt", "content": "x"}))
            outside_result = json.loads(tools.call("read_file", {"path": "../outside.txt"}))
            self.assertTrue(read_result["ok"])
            self.assertTrue(write_result["ok"])
            self.assertIn("declined", write_result["result"])
            self.assertFalse(outside_result["ok"])
            self.assertFalse((root / "new.txt").exists())

    def test_session_name_cannot_escape_state_directory(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            memory = SessionMemory(root / ".state", "../unsafe/session")
            self.assertEqual(memory.path.parent, root / ".state" / "sessions")

    def test_session_memory_can_list_search_and_clear_sessions(self) -> None:
        with TemporaryDirectory() as directory:
            state_dir = Path(directory) / ".state"
            memory = SessionMemory(state_dir, "work")
            memory.append({"role": "user", "content": "Find the deployment note"})
            self.assertEqual(SessionMemory.list_sessions(state_dir), ["work"])
            self.assertEqual(len(memory.search("deployment")), 1)
            memory.clear()
            self.assertEqual(SessionMemory.list_sessions(state_dir), [])

    def test_agent_completes_tool_call_loop(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "hello.txt").write_text("hello", encoding="utf-8")
            settings = Settings(
                api_key="test-key",
                model="test-model",
                base_url="http://localhost",
                workspace=root,
                state_dir=root / ".state",
                allow_commands=False,
            )
            agent = OdeuiusAgent(settings)
            replies = iter(
                [
                    {
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call-1",
                                "function": {
                                    "name": "read_file",
                                    "arguments": '{"path":"hello.txt"}',
                                },
                            }
                        ],
                    },
                    {"role": "assistant", "content": "Read successfully."},
                ]
            )
            agent.provider.complete = lambda messages, tools: next(replies)
            self.assertEqual(agent.ask("Read hello.txt"), "Read successfully.")
            self.assertEqual(len(agent.memory.search("hello.txt")), 1)


if __name__ == "__main__":
    unittest.main()
