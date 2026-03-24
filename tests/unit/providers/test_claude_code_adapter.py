"""Unit tests for the Devin-backed completion adapter and legacy shim."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from ouroboros.core.types import Result
from ouroboros.providers.base import CompletionConfig, Message, MessageRole
from ouroboros.providers.claude_code_adapter import ClaudeCodeAdapter
from ouroboros.providers.devin_cli_adapter import DevinCLIAdapter
from ouroboros.providers.devin_cli_backend import DevinRunResult


class TestLegacyShim:
    """Tests for the legacy ClaudeCodeAdapter shim."""

    def test_legacy_shim_is_devin_adapter(self) -> None:
        adapter = ClaudeCodeAdapter()
        assert isinstance(adapter, DevinCLIAdapter)


class TestBuildPrompt:
    """Test _build_prompt behavior."""

    def test_build_prompt_no_system_messages(self) -> None:
        adapter = DevinCLIAdapter()
        messages = [
            Message(role=MessageRole.USER, content="Hello"),
            Message(role=MessageRole.ASSISTANT, content="Hi there"),
            Message(role=MessageRole.USER, content="How are you?"),
        ]

        prompt = adapter._build_prompt(messages)

        assert "User: Hello" in prompt
        assert "Assistant: Hi there" in prompt
        assert "User: How are you?" in prompt

    def test_build_prompt_warns_on_leaked_system_message(self) -> None:
        adapter = DevinCLIAdapter()
        messages = [
            Message(role=MessageRole.SYSTEM, content="You are helpful"),
            Message(role=MessageRole.USER, content="Hello"),
        ]

        with patch("ouroboros.providers.devin_cli_adapter.log") as mock_log:
            prompt = adapter._build_prompt(messages)

        assert "System: You are helpful" in prompt
        mock_log.warning.assert_called_once()
        assert "system_message_in_build_prompt" in mock_log.warning.call_args[0][0]

    def test_build_prompt_empty_messages(self) -> None:
        adapter = DevinCLIAdapter()
        prompt = adapter._build_prompt([])

        assert prompt == "Please respond to the above conversation."


class TestComplete:
    """Tests for complete()."""

    @pytest.mark.asyncio
    async def test_system_prompt_extracted_and_passed(self) -> None:
        adapter = DevinCLIAdapter()
        captured: dict[str, object] = {}

        async def fake_run(**kwargs):
            captured.update(kwargs)
            return Result.ok(
                DevinRunResult(
                    content="response",
                    session_id="sess_complete",
                    model="sonnet",
                    permission_mode="auto",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        result = await adapter.complete(
            [
                Message(role=MessageRole.SYSTEM, content="You are a Socratic interviewer."),
                Message(role=MessageRole.USER, content="I want to build a CLI tool"),
            ],
            CompletionConfig(model="claude-sonnet-4-6"),
        )

        assert result.is_ok
        assert result.value.content == "response"
        assert result.value.model == "sonnet"
        assert captured["system_prompt"] == "You are a Socratic interviewer."
        assert captured["tools"] == ["Read", "Glob", "Grep"]
        prompt_arg = str(captured["prompt"])
        assert "You are a Socratic interviewer." not in prompt_arg
        assert "User: I want to build a CLI tool" in prompt_arg

    @pytest.mark.asyncio
    async def test_allowed_tools_none_enables_mcp(self) -> None:
        adapter = DevinCLIAdapter(allowed_tools=None)
        captured: dict[str, object] = {}

        async def fake_run(**kwargs):
            captured.update(kwargs)
            return Result.ok(
                DevinRunResult(
                    content="ok",
                    session_id="sess_mcp",
                    model=None,
                    permission_mode="dangerous",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        result = await adapter.complete(
            [Message(role=MessageRole.USER, content="Explore the repo")],
            CompletionConfig(model="claude-opus-4-6"),
        )

        assert result.is_ok
        assert captured["allow_mcp"] is True
        assert captured["tools"] == ["Read", "Glob", "Grep"]

    @pytest.mark.asyncio
    async def test_explicit_allowed_tools_disable_mcp(self) -> None:
        adapter = DevinCLIAdapter(allowed_tools=["Read"], permission_mode="dangerous")
        captured: dict[str, object] = {}

        async def fake_run(**kwargs):
            captured.update(kwargs)
            return Result.ok(
                DevinRunResult(
                    content='{"status": "ok"}',
                    session_id="sess_tools",
                    model=None,
                    permission_mode="dangerous",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        result = await adapter.complete(
            [Message(role=MessageRole.USER, content="Return JSON")],
            CompletionConfig(
                model="claude-sonnet-4-6",
                response_format={"type": "json_object"},
            ),
        )

        assert result.is_ok
        assert result.value.content == '{"status": "ok"}'
        assert captured["allow_mcp"] is False
        assert captured["tools"] == ["Read"]
        assert captured["permission_mode"] == "dangerous"
        assert captured["response_format"] == {"type": "json_object"}

    @pytest.mark.asyncio
    async def test_on_message_receives_thinking_event(self) -> None:
        seen: list[tuple[str, str]] = []
        adapter = DevinCLIAdapter(on_message=lambda kind, text: seen.append((kind, text)))

        async def fake_run(**kwargs):
            return Result.ok(
                DevinRunResult(
                    content="done",
                    session_id="sess_callback",
                    model=None,
                    permission_mode="auto",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        result = await adapter.complete(
            [Message(role=MessageRole.USER, content="Say done")],
            CompletionConfig(model="claude-sonnet-4-6"),
        )

        assert result.is_ok
        assert seen == [("thinking", "Running via Devin CLI")]
