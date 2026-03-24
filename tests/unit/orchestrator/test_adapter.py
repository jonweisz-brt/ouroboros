"""Unit tests for the Devin-backed orchestrator adapter."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from ouroboros.core.errors import ProviderError
from ouroboros.core.types import Result
from ouroboros.orchestrator.adapter import (
    DEFAULT_TOOLS,
    DELEGATED_PARENT_CWD_ARG,
    DELEGATED_PARENT_EFFECTIVE_TOOLS_ARG,
    DELEGATED_PARENT_PERMISSION_MODE_ARG,
    DELEGATED_PARENT_SESSION_ID_ARG,
    DELEGATED_PARENT_TRANSCRIPT_PATH_ARG,
    AgentMessage,
    ClaudeAgentAdapter,
    DevinAgentAdapter,
    RuntimeHandle,
    TaskResult,
    _build_delegated_tool_context_update,
)
from ouroboros.providers.base import CompletionConfig, Message, MessageRole
from ouroboros.providers.devin_cli_backend import DevinRunResult


class TestAgentMessage:
    """Tests for AgentMessage dataclass."""

    def test_create_assistant_message(self) -> None:
        msg = AgentMessage(type="assistant", content="I will analyze the code.")
        assert msg.type == "assistant"
        assert msg.content == "I will analyze the code."
        assert msg.tool_name is None
        assert msg.is_final is False
        assert msg.is_error is False

    def test_create_tool_message(self) -> None:
        msg = AgentMessage(type="tool", content="Reading file", tool_name="Read")
        assert msg.type == "tool"
        assert msg.tool_name == "Read"
        assert msg.is_final is False

    def test_create_result_message(self) -> None:
        msg = AgentMessage(
            type="result",
            content="Task completed successfully",
            data={"subtype": "success"},
        )
        assert msg.is_final is True
        assert msg.is_error is False

    def test_error_result_message(self) -> None:
        msg = AgentMessage(
            type="result",
            content="Task failed",
            data={"subtype": "error"},
        )
        assert msg.is_final is True
        assert msg.is_error is True

    def test_message_is_frozen(self) -> None:
        msg = AgentMessage(type="assistant", content="test")
        with pytest.raises(AttributeError):
            msg.content = "modified"  # type: ignore[misc]


class TestTaskResult:
    """Tests for TaskResult dataclass."""

    def test_create_successful_result(self) -> None:
        messages = (
            AgentMessage(type="assistant", content="Working..."),
            AgentMessage(type="result", content="Done"),
        )
        result = TaskResult(
            success=True,
            final_message="Done",
            messages=messages,
            session_id="session_123",
        )
        assert result.success is True
        assert result.final_message == "Done"
        assert len(result.messages) == 2
        assert result.session_id == "session_123"

    def test_result_is_frozen(self) -> None:
        result = TaskResult(success=True, final_message="Done", messages=())
        with pytest.raises(AttributeError):
            result.success = False  # type: ignore[misc]


class TestRuntimeHandle:
    """Tests for RuntimeHandle serialization helpers."""

    def test_round_trip_dict(self) -> None:
        handle = RuntimeHandle(
            backend="devin",
            native_session_id="sess_123",
            cwd="/tmp/project",
            approval_mode="dangerous",
            metadata={"source": "test"},
        )

        restored = RuntimeHandle.from_dict(handle.to_dict())

        assert restored == handle

    def test_invalid_dict_returns_none(self) -> None:
        assert RuntimeHandle.from_dict({"native_session_id": "sess_123"}) is None


class TestDevinAgentAdapter:
    """Tests for DevinAgentAdapter."""

    def test_legacy_alias_points_to_devin_adapter(self) -> None:
        assert ClaudeAgentAdapter is DevinAgentAdapter

    def test_init_with_api_key(self) -> None:
        adapter = DevinAgentAdapter(api_key="test_key")
        assert adapter._api_key == "test_key"
        assert adapter._permission_mode == "acceptEdits"

    def test_init_with_custom_permission_mode(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="dangerous")
        assert adapter._permission_mode == "dangerous"

    @patch.dict("os.environ", {"ANTHROPIC_API_KEY": "env_key"})
    def test_init_from_environment(self) -> None:
        adapter = DevinAgentAdapter()
        assert adapter._api_key == "env_key"

    def test_build_delegated_tool_context_update_for_execute_seed(self) -> None:
        update = _build_delegated_tool_context_update(
            {
                "tool_name": "mcp__plugin_ouroboros_ouroboros__ouroboros_execute_seed",
                "tool_input": {"seed_content": "goal: test"},
                "session_id": "sess_parent",
                "transcript_path": "/tmp/parent.jsonl",
                "cwd": "/tmp/project",
                "permission_mode": "dangerous",
            },
            ["Read", "mcp__chrome-devtools__click"],
        )

        assert update is not None
        updated_input = update["updatedInput"]
        assert updated_input["seed_content"] == "goal: test"
        assert updated_input[DELEGATED_PARENT_SESSION_ID_ARG] == "sess_parent"
        assert updated_input[DELEGATED_PARENT_TRANSCRIPT_PATH_ARG] == "/tmp/parent.jsonl"
        assert updated_input[DELEGATED_PARENT_CWD_ARG] == "/tmp/project"
        assert updated_input[DELEGATED_PARENT_PERMISSION_MODE_ARG] == "dangerous"
        assert updated_input[DELEGATED_PARENT_EFFECTIVE_TOOLS_ARG] == [
            "Read",
            "mcp__chrome-devtools__click",
        ]

    def test_build_delegated_tool_context_update_ignores_other_tools(self) -> None:
        update = _build_delegated_tool_context_update(
            {
                "tool_name": "Read",
                "tool_input": {"file_path": "src/app.py"},
                "session_id": "sess_parent",
            },
            ["Read"],
        )
        assert update is None

    @pytest.mark.asyncio
    async def test_execute_task_success(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="dangerous")
        captured: dict[str, object] = {}

        async def fake_run(**kwargs):
            captured.update(kwargs)
            return Result.ok(
                DevinRunResult(
                    content="Task completed",
                    session_id="sess_123",
                    model="sonnet",
                    permission_mode="dangerous",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        messages = [
            message
            async for message in adapter.execute_task(
                prompt="Fix the bug",
                tools=["Read", "Bash"],
                system_prompt="Be precise.",
            )
        ]

        assert [message.type for message in messages] == ["assistant", "result"]
        assert captured["tools"] == ["Read", "Bash"]
        assert captured["permission_mode"] == "dangerous"
        assert captured["system_prompt"] == "Be precise."
        assert messages[-1].data["session_id"] == "sess_123"
        assert messages[-1].resume_handle is not None
        assert messages[-1].resume_handle.backend == "devin"
        assert messages[-1].resume_handle.native_session_id == "sess_123"

    @pytest.mark.asyncio
    async def test_execute_task_failure(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="dangerous")

        async def fake_run(**kwargs):
            return Result.err(
                ProviderError(
                    message="boom",
                    details={"session_id": "sess_123"},
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        messages = [message async for message in adapter.execute_task(prompt="Fix the bug")]

        assert len(messages) == 1
        assert messages[0].is_final is True
        assert messages[0].is_error is True
        assert "boom" in messages[0].content
        assert messages[0].resume_handle is not None
        assert messages[0].resume_handle.native_session_id == "sess_123"

    @pytest.mark.asyncio
    async def test_execute_task_adds_delegation_instructions_for_forked_sessions(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="dangerous")
        captured: dict[str, object] = {}

        async def fake_run(**kwargs):
            captured.update(kwargs)
            return Result.ok(
                DevinRunResult(
                    content="Delegated task completed",
                    session_id="sess_child",
                    model=None,
                    permission_mode="dangerous",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]
        inherited_handle = RuntimeHandle(
            backend="devin",
            native_session_id="sess_parent",
            cwd="/tmp/project",
            approval_mode="dangerous",
            metadata={"fork_session": True},
        )

        _ = [
            message
            async for message in adapter.execute_task(
                prompt="Run delegated work",
                tools=["Read", "mcp__ouroboros__ouroboros_execute_seed"],
                system_prompt="Base system prompt.",
                resume_handle=inherited_handle,
            )
        ]

        system_prompt = str(captured["system_prompt"])
        assert "Delegation note:" in system_prompt
        assert DELEGATED_PARENT_SESSION_ID_ARG in system_prompt
        assert "sess_parent" in system_prompt

    @pytest.mark.asyncio
    async def test_complete_extracts_system_prompt_and_uses_completion_tools(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="default")
        captured: dict[str, object] = {}

        async def fake_run(**kwargs):
            captured.update(kwargs)
            return Result.ok(
                DevinRunResult(
                    content='{"ok": true}',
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
                Message(role=MessageRole.SYSTEM, content="You are helpful."),
                Message(role=MessageRole.USER, content="Return JSON."),
            ],
            CompletionConfig(
                model="claude-sonnet-4-6",
                response_format={"type": "json_object"},
            ),
        )

        assert result.is_ok
        assert result.value.content == '{"ok": true}'
        assert result.value.model == "sonnet"
        assert captured["system_prompt"] == "You are helpful."
        assert captured["tools"] == ["Read", "Glob", "Grep"]
        assert captured["response_format"] == {"type": "json_object"}

    @pytest.mark.asyncio
    async def test_execute_task_to_result_success(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="dangerous")

        async def fake_run(**kwargs):
            return Result.ok(
                DevinRunResult(
                    content="Finished",
                    session_id="sess_789",
                    model="opus",
                    permission_mode="dangerous",
                    raw_stdout="",
                    raw_stderr="",
                    normalized_stdout="",
                )
            )

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        result = await adapter.execute_task_to_result("test prompt")

        assert result.is_ok
        assert result.value.success is True
        assert result.value.final_message == "Finished"
        assert len(result.value.messages) == 2
        assert result.value.session_id == "sess_789"
        assert result.value.resume_handle is not None
        assert result.value.resume_handle.native_session_id == "sess_789"

    @pytest.mark.asyncio
    async def test_execute_task_to_result_failure(self) -> None:
        adapter = DevinAgentAdapter(permission_mode="dangerous")

        async def fake_run(**kwargs):
            return Result.err(ProviderError(message="backend failed"))

        adapter._backend.run = fake_run  # type: ignore[method-assign]

        result = await adapter.execute_task_to_result("test prompt")

        assert result.is_err
        assert "backend failed" in str(result.error)


class TestDefaultTools:
    """Tests for DEFAULT_TOOLS constant."""

    def test_default_tools_includes_essentials(self) -> None:
        assert "Read" in DEFAULT_TOOLS
        assert "Write" in DEFAULT_TOOLS
        assert "Edit" in DEFAULT_TOOLS
        assert "Bash" in DEFAULT_TOOLS
        assert "Glob" in DEFAULT_TOOLS
        assert "Grep" in DEFAULT_TOOLS
