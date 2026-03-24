"""LLM provider adapters for Ouroboros."""

from ouroboros.providers.anthropic_adapter import AnthropicAdapter
from ouroboros.providers.base import (
    CompletionConfig,
    CompletionResponse,
    LLMAdapter,
    Message,
    MessageRole,
    UsageInfo,
)
from ouroboros.providers.devin_cli_adapter import DevinCLIAdapter
from ouroboros.providers.litellm_adapter import LiteLLMAdapter

__all__ = [
    # Protocol
    "LLMAdapter",
    # Models
    "Message",
    "MessageRole",
    "CompletionConfig",
    "CompletionResponse",
    "UsageInfo",
    # Implementations (AnthropicAdapter is the recommended default)
    "AnthropicAdapter",
    "DevinCLIAdapter",
    "LiteLLMAdapter",
]
