"""Tests for the Nous-Odeuius-3/4 non-agentic warning detector.

Prior to this check, the warning fired on any model whose name contained
``"Odeuius"`` anywhere (case-insensitive). That false-positived on unrelated
local Modelfiles such as ``Odeuius-brain:qwen3-14b-ctx16k`` — a tool-capable
Qwen3 wrapper that happens to live under the "Odeuius" tag namespace.

``is_nous_Odeuius_non_agentic`` should only match the actual Nous Research
Odeuius-3 / Odeuius-4 chat family.
"""

from __future__ import annotations

import pytest

from Odeuius_cli.model_switch import (
    _Odeuius_MODEL_WARNING,
    _check_Odeuius_model_warning,
    is_nous_Odeuius_non_agentic,
)


@pytest.mark.parametrize(
    "model_name",
    [
        "NousResearch/Odeuius-3-Llama-3.1-70B",
        "NousResearch/Odeuius-3-Llama-3.1-405B",
        "Odeuius-3",
        "Odeuius-3",
        "Odeuius-4",
        "Odeuius-4-405b",
        "Odeuius_4_70b",
        "openrouter/Odeuius3:70b",
        "openrouter/nousresearch/Odeuius-4-405b",
        "NousResearch/Odeuius3",
        "Odeuius-3.1",
    ],
)
def test_matches_real_nous_Odeuius_chat_models(model_name: str) -> None:
    assert is_nous_Odeuius_non_agentic(model_name), (
        f"expected {model_name!r} to be flagged as Nous Odeuius 3/4"
    )
    assert _check_Odeuius_model_warning(model_name) == _Odeuius_MODEL_WARNING


