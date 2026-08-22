import asyncio
import sys
import tempfile
from pathlib import Path

from .base_tool import BaseTool


class ExecuteCodeTool(BaseTool):
    name = "execute_python"
    description = (
        "Execute Python code in a temporary working directory and return "
        "stdout and stderr. Use this only when actual code execution is "
        "necessary."
    )

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "Python code to execute"
                },
                "timeout": {
                    "type": "integer",
                    "description": "Maximum execution time in seconds",
                    "minimum": 1,
                    "maximum": 30
                }
            },
            "required": [
                "code"
            ],
            "additionalProperties": False
        }

    async def execute(self, arguments: dict) -> str:
        code = arguments.get("code")

        if not isinstance(code, str) or not code.strip():
            return "Execution failed: code must be a non-empty string."

        timeout = arguments.get("timeout", 10)

        if not isinstance(timeout, int):
            timeout = 10

        timeout = max(1, min(timeout, 30))

        temporary_directory = tempfile.TemporaryDirectory()

        try:
            directory = Path(temporary_directory.name)
            script_path = directory / "script.py"

            await asyncio.to_thread(
                script_path.write_text,
                code,
                encoding="utf-8"
            )

            process = await asyncio.create_subprocess_exec(
                sys.executable,
                str(script_path),
                cwd=str(directory),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()

                return (
                    f"Execution timed out after {timeout} seconds."
                )

            stdout_text = stdout.decode(
                "utf-8",
                errors="replace"
            )

            stderr_text = stderr.decode(
                "utf-8",
                errors="replace"
            )

            result_parts = [
                f"Exit code: {process.returncode}"
            ]

            if stdout_text:
                result_parts.append(
                    f"STDOUT:\n{stdout_text}"
                )

            if stderr_text:
                result_parts.append(
                    f"STDERR:\n{stderr_text}"
                )

            return "\n\n".join(result_parts)

        except Exception as exc:
            return f"Execution failed: {type(exc).__name__}: {exc}"

        finally:
            temporary_directory.cleanup()