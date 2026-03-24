"""Compatibility shim for the legacy ClaudeCodeAdapter import path."""

from ouroboros.providers.devin_cli_adapter import DevinCLIAdapter


class ClaudeCodeAdapter(DevinCLIAdapter):
    """Backward-compatible alias for the Devin-backed CLI adapter."""


__all__ = ["ClaudeCodeAdapter"]
