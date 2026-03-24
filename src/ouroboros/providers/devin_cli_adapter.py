"""LLM adapter backed by the Devin CLI."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from ouroboros.core.errors import ProviderError
from ouroboros.core.types import Result
from ouroboros.observability.logging import get_logger
from ouroboros.providers.base import (
    CompletionConfig,
    CompletionResponse,
    Message,
    MessageRole,
    UsageInfo,
)
from ouroboros.providers.devin_cli_backend import (
    DevinCLIBackend,
    build_conversation_prompt,
    normalize_model_name,
)

log = get_logger(__name__)


class DevinCLIAdapter:
    """LLM adapter that routes completions through `devin -p`."""

    def __init__(
        self,
        permission_mode: str = "default",
        cli_path: str | Path | None = None,
        allowed_tools: list[str] | None = None,
        max_turns: int = 1,
        on_message: Callable[[str, str], None] | None = None,
        model: str | None = None,
    ) -> None:
        self._permission_mode = permission_mode
        self._backend = DevinCLIBackend(cli_path)
        self._allowed_tools = allowed_tools
        self._max_turns = max_turns
        self._on_message = on_message
        self._model = model

        log.info(
            "devin_cli_adapter.initialized",
            permission_mode=permission_mode,
            cli_path=str(self._backend.cli_path) if self._backend.cli_path else None,
            allowed_tools=allowed_tools,
            max_turns=max_turns,
        )

    async def complete(
        self,
        messages: list[Message],
        config: CompletionConfig,
    ) -> Result[CompletionResponse, ProviderError]:
        """Make a completion request through the Devin CLI."""
        system_prompt = next(
            (message.content for message in messages if message.role == MessageRole.SYSTEM),
            None,
        )
        conversation = [
            (message.role.value, message.content)
            for message in messages
            if message.role != MessageRole.SYSTEM
        ]
        prompt = self._build_prompt(
            [message for message in messages if message.role != MessageRole.SYSTEM]
        )

        if self._on_message:
            self._on_message("thinking", "Running via Devin CLI")

        tools = self._allowed_tools if self._allowed_tools is not None else ["Read", "Glob", "Grep"]
        run_result = await self._backend.run(
            prompt=prompt,
            tools=tools,
            system_prompt=system_prompt,
            permission_mode=self._permission_mode,
            model=config.model or self._model,
            response_format=config.response_format,
            allow_mcp=self._allowed_tools is None,
        )
        if run_result.is_err:
            return Result.err(run_result.error)

        model = normalize_model_name(config.model or self._model) or "devin-cli"
        return Result.ok(
            CompletionResponse(
                content=run_result.value.content,
                model=model,
                usage=UsageInfo(
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                ),
                finish_reason="stop",
                raw_response={
                    "conversation": conversation,
                    "session_id": run_result.value.session_id,
                    "permission_mode": run_result.value.permission_mode,
                },
            )
        )

    def _build_prompt(self, messages: list[Message]) -> str:
        """Build the prompt sent to Devin from a conversation history."""
        prompt_messages: list[tuple[str, str]] = []
        for message in messages:
            if message.role == MessageRole.SYSTEM:
                log.warning(
                    "devin_cli_adapter.system_message_in_build_prompt",
                    hint="System messages should be extracted before calling _build_prompt()",
                )
                prompt_messages.append(("system", message.content))
            else:
                prompt_messages.append((message.role.value, message.content))
        return build_conversation_prompt(prompt_messages)


__all__ = ["DevinCLIAdapter"]
