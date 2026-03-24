"""Shared Devin CLI backend helpers for Ouroboros adapters."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from uuid import uuid4

from ouroboros.config import get_cli_path
from ouroboros.core.errors import ProviderError
from ouroboros.core.types import Result
from ouroboros.observability.logging import get_logger

log = get_logger(__name__)

_ANSI_ESCAPE_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")

_DESTRUCTIVE_PERMISSION_MODE = "dangerous"
_SAFE_PERMISSION_MODE = "auto"

_MODEL_ALIASES: dict[str, str] = {
    "opus": "opus",
    "claude-opus-4.6": "claude-opus-4.6",
    "claude-opus-4-6": "claude-opus-4.6",
    "claude-opus-4-6-thinking": "claude-opus-4.6",
    "claude-opus-4.5": "claude-opus-4.5",
    "claude-opus-4-5": "claude-opus-4.5",
    "claude-opus-4-5-thinking": "claude-opus-4.5",
    "sonnet": "sonnet",
    "claude-sonnet-4.5": "claude-sonnet-4.5",
    "claude-sonnet-4-5": "claude-sonnet-4.5",
    "claude-sonnet-4-20250514": "claude-sonnet-4.5",
    "claude-sonnet-4-20250520": "claude-sonnet-4.5",
    "claude-sonnet-4.6": "sonnet",
    "claude-sonnet-4-6": "sonnet",
    "claude-sonnet-4": "claude-sonnet-4",
    "swe": "swe",
    "swe-1.5": "swe-1.5",
    "swe-1.5-free": "swe-1.5-free",
    "codex": "codex",
    "codex-5.3": "codex-5.3",
    "gemini": "gemini",
    "gemini-3-pro": "gemini-3-pro",
    "gemini-3-flash": "gemini-3-flash",
}


@dataclass(frozen=True, slots=True)
class DevinRunResult:
    """Result from a non-interactive Devin CLI invocation."""

    content: str
    session_id: str | None
    model: str | None
    permission_mode: str
    raw_stdout: str
    raw_stderr: str
    normalized_stdout: str


def normalize_permission_mode(permission_mode: str | None) -> str:
    """Map legacy adapter permission modes to Devin CLI modes."""
    if not permission_mode:
        return _SAFE_PERMISSION_MODE

    normalized = permission_mode.strip()
    mapping = {
        "acceptEdits": _DESTRUCTIVE_PERMISSION_MODE,
        "bypassPermissions": _DESTRUCTIVE_PERMISSION_MODE,
        "default": _SAFE_PERMISSION_MODE,
        "normal": _SAFE_PERMISSION_MODE,
        "auto": _SAFE_PERMISSION_MODE,
        "dangerous": _DESTRUCTIVE_PERMISSION_MODE,
        "bypass": _DESTRUCTIVE_PERMISSION_MODE,
    }
    return mapping.get(normalized, _SAFE_PERMISSION_MODE)


def normalize_model_name(model: str | None) -> str | None:
    """Normalize legacy model identifiers to Devin-supported names."""
    if not model:
        return None

    normalized = model.strip()
    if not normalized or normalized == "default":
        return None

    for prefix in ("openrouter/anthropic/", "anthropic/", "openrouter/"):
        if normalized.startswith(prefix):
            normalized = normalized[len(prefix) :]
            break

    normalized = normalized.replace("_", "-")
    alias = _MODEL_ALIASES.get(normalized)
    if alias:
        return alias

    lowered = normalized.lower()
    if lowered.startswith("claude-opus-4.6") or lowered.startswith("claude-opus-4-6"):
        return "claude-opus-4.6"
    if lowered.startswith("claude-opus-4.5") or lowered.startswith("claude-opus-4-5"):
        return "claude-opus-4.5"
    if lowered.startswith("claude-sonnet-4.5") or lowered.startswith("claude-sonnet-4-5"):
        return "claude-sonnet-4.5"
    if lowered.startswith("claude-sonnet-4"):
        return "claude-sonnet-4"

    log.debug("devin_cli_backend.model_unsupported", requested_model=model)
    return None


def build_permissions(
    *,
    tools: list[str] | None,
    working_directory: str,
    allow_mcp: bool = False,
) -> dict[str, list[str]]:
    """Build a least-privilege Devin permissions config for a tool set."""
    tool_set = {tool for tool in tools or [] if tool}
    cwd = Path(working_directory).expanduser().resolve()
    cwd_glob = cwd.as_posix().rstrip("/") + "/**"

    allow: set[str] = set()
    deny: set[str] = set()

    if "Read" in tool_set:
        allow.add("read")
    else:
        deny.add("read")

    if "Glob" in tool_set or "LS" in tool_set:
        allow.add("glob")
    else:
        deny.add("glob")

    if "Grep" in tool_set:
        allow.add("grep")
    else:
        deny.add("grep")

    if {"Write", "Edit", "NotebookEdit"} & tool_set:
        allow.update(("edit", f"Write({cwd_glob})"))
    else:
        deny.add("edit")

    if "Bash" in tool_set:
        allow.add("exec")
    else:
        deny.add("exec")

    if {"Read", "Glob", "Grep", "LS"} & tool_set:
        allow.add(f"Read({cwd_glob})")

    if {"WebFetch", "WebSearch"} & tool_set:
        allow.add("Fetch(*)")
    else:
        deny.add("Fetch(*)")

    mcp_tools = sorted(tool for tool in tool_set if tool.startswith("mcp__"))
    if mcp_tools:
        allow.update(mcp_tools)
    elif allow_mcp:
        allow.add("mcp__*")
    else:
        deny.add("mcp__*")

    return {
        "allow": sorted(allow),
        "deny": sorted(deny),
        "ask": [],
    }


def build_conversation_prompt(messages: list[tuple[str, str]]) -> str:
    """Build a simple chat transcript prompt."""
    if not messages:
        return "Please respond to the above conversation."

    parts: list[str] = []
    for role, content in messages:
        label = role.capitalize()
        parts.append(f"{label}: {content}")
    return "\n\n".join(parts)


class DevinCLIBackend:
    """Wrapper around non-interactive Devin CLI invocations."""

    def __init__(self, cli_path: str | Path | None = None) -> None:
        self._cli_path = self._resolve_cli_path(cli_path)

    @property
    def cli_path(self) -> Path | None:
        """Return the resolved Devin CLI path, if available."""
        return self._cli_path

    async def run(
        self,
        *,
        prompt: str,
        tools: list[str] | None,
        system_prompt: str | None = None,
        permission_mode: str | None = None,
        model: str | None = None,
        response_format: dict[str, object] | None = None,
        resume_session_id: str | None = None,
        working_directory: str | None = None,
        allow_mcp: bool = False,
    ) -> Result[DevinRunResult, ProviderError]:
        """Run a single non-interactive Devin CLI request."""
        if self._cli_path is None:
            return Result.err(
                ProviderError(
                    message="Devin CLI not found. Install Devin or set OUROBOROS_DEVIN_CLI_PATH.",
                )
            )

        cwd = str(Path(working_directory or os.getcwd()).expanduser().resolve())
        effective_permission_mode = normalize_permission_mode(permission_mode)
        effective_model = normalize_model_name(model)
        result_token = uuid4().hex
        session_tag = None
        if not resume_session_id:
            session_tag = f"OUROBOROS_SESSION_{uuid4().hex[:12]}"

        invocation_prompt = self._build_invocation_prompt(
            prompt=prompt,
            system_prompt=system_prompt,
            tools=tools or [],
            response_format=response_format,
            result_token=result_token,
            session_tag=session_tag,
        )
        permissions = build_permissions(
            tools=tools,
            working_directory=cwd,
            allow_mcp=allow_mcp,
        )

        return await asyncio.to_thread(
            self._run_sync,
            prompt=invocation_prompt,
            permissions=permissions,
            permission_mode=effective_permission_mode,
            model=effective_model,
            result_token=result_token,
            session_tag=session_tag,
            resume_session_id=resume_session_id,
            working_directory=cwd,
        )

    def _resolve_cli_path(self, cli_path: str | Path | None) -> Path | None:
        """Resolve the Devin CLI path from overrides or PATH."""
        candidates: list[str] = []

        if cli_path:
            candidates.append(str(cli_path))

        env_override = os.environ.get("OUROBOROS_DEVIN_CLI_PATH", "").strip()
        if env_override:
            candidates.append(env_override)

        legacy_override = get_cli_path()
        if legacy_override:
            candidates.append(legacy_override)

        detected = shutil.which("devin")
        if detected:
            candidates.append(detected)

        for candidate in candidates:
            resolved = Path(candidate).expanduser()
            try:
                resolved = resolved.resolve()
            except FileNotFoundError:
                continue
            if resolved.is_file() and os.access(resolved, os.X_OK):
                return resolved

        return None

    def _build_invocation_prompt(
        self,
        *,
        prompt: str,
        system_prompt: str | None,
        tools: list[str],
        response_format: dict[str, object] | None,
        result_token: str,
        session_tag: str | None,
    ) -> str:
        """Wrap a task prompt with deterministic output markers."""
        start_marker = self._start_marker(result_token)
        end_marker = self._end_marker(result_token)

        sections: list[str] = []
        if session_tag:
            sections.append(session_tag)

        if system_prompt:
            sections.append(f"System instructions:\n{system_prompt.strip()}")

        if tools:
            sections.append(
                "Available capabilities for this run:\n"
                + "\n".join(f"- {tool}" for tool in tools)
            )

        sections.append(f"Task:\n{prompt.strip()}")

        if response_format and response_format.get("type") == "json_schema":
            schema = response_format.get("json_schema", {})
            sections.append(
                "Output requirements:\n"
                "Return only JSON matching this schema between the result markers.\n"
                "Do not use Markdown fences.\n"
                f"{json.dumps(schema, indent=2, sort_keys=True)}"
            )
        elif response_format and response_format.get("type") == "json_object":
            sections.append(
                "Output requirements:\n"
                "Return only a valid JSON object between the result markers.\n"
                "Do not use Markdown fences."
            )
        else:
            sections.append(
                "Output requirements:\n"
                "Put your final answer between the result markers exactly once.\n"
                "Do not include any content after the closing marker."
            )

        sections.append(
            "Result markers:\n"
            f"{start_marker}\n"
            "<final response here>\n"
            f"{end_marker}"
        )
        return "\n\n".join(section for section in sections if section.strip())

    def _run_sync(
        self,
        *,
        prompt: str,
        permissions: dict[str, list[str]],
        permission_mode: str,
        model: str | None,
        result_token: str,
        session_tag: str | None,
        resume_session_id: str | None,
        working_directory: str,
    ) -> Result[DevinRunResult, ProviderError]:
        """Run Devin CLI synchronously inside a worker thread."""
        assert self._cli_path is not None

        config_path: str | None = None
        prompt_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".json",
                prefix="ouroboros-devin-config-",
                delete=False,
            ) as config_file:
                json.dump(
                    {
                        "agent": {"show_history_on_continue": False},
                        "permissions": permissions,
                        "read_config_from": {
                            "cursor": False,
                            "windsurf": False,
                            "claude": False,
                        },
                    },
                    config_file,
                )
                config_path = config_file.name

            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".txt",
                prefix="ouroboros-devin-prompt-",
                delete=False,
            ) as prompt_file:
                prompt_file.write(prompt)
                prompt_path = prompt_file.name

            cmd = [
                str(self._cli_path),
                "--config",
                config_path,
                "--permission-mode",
                permission_mode,
                "--print",
                "--prompt-file",
                prompt_path,
            ]
            if model:
                cmd.extend(["--model", model])
            if resume_session_id:
                cmd.extend(["--resume", resume_session_id])

            log.info(
                "devin_cli_backend.run_started",
                cli_path=str(self._cli_path),
                working_directory=working_directory,
                permission_mode=permission_mode,
                model=model,
                resume_session_id=resume_session_id,
            )

            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False,
                cwd=working_directory,
            )

            normalized_stdout = self._normalize_output(completed.stdout)
            session_id = resume_session_id or self._lookup_session_id(
                working_directory=working_directory,
                session_tag=session_tag,
            )

            if completed.returncode != 0:
                return Result.err(
                    ProviderError(
                        message=(
                            f"Devin CLI failed with exit code {completed.returncode}: "
                            f"{(completed.stderr or completed.stdout).strip()}"
                        ),
                        details={
                            "returncode": completed.returncode,
                            "stdout": normalized_stdout,
                            "stderr": completed.stderr,
                            "session_id": session_id,
                        },
                    )
                )

            content = self._extract_content(normalized_stdout, result_token)
            if content is None:
                return Result.err(
                    ProviderError(
                        message="Failed to parse marked content from Devin CLI output.",
                        details={
                            "stdout": normalized_stdout,
                            "stderr": completed.stderr,
                            "session_id": session_id,
                        },
                    )
                )

            log.info(
                "devin_cli_backend.run_completed",
                session_id=session_id,
                output_length=len(content),
            )

            return Result.ok(
                DevinRunResult(
                    content=content,
                    session_id=session_id,
                    model=model,
                    permission_mode=permission_mode,
                    raw_stdout=completed.stdout,
                    raw_stderr=completed.stderr,
                    normalized_stdout=normalized_stdout,
                )
            )
        except OSError as e:
            return Result.err(
                ProviderError(
                    message=f"Failed to execute Devin CLI: {e}",
                    details={"working_directory": working_directory},
                )
            )
        finally:
            for temp_path in (config_path, prompt_path):
                if temp_path:
                    try:
                        os.unlink(temp_path)
                    except FileNotFoundError:
                        pass

    def _lookup_session_id(
        self,
        *,
        working_directory: str,
        session_tag: str | None,
    ) -> str | None:
        """Resolve the created session ID from `devin list` output."""
        if not session_tag:
            return None
        assert self._cli_path is not None

        completed = subprocess.run(
            [str(self._cli_path), "list", "--format", "json"],
            capture_output=True,
            text=True,
            check=False,
            cwd=working_directory,
        )
        if completed.returncode != 0:
            return None

        try:
            sessions = json.loads(completed.stdout)
        except json.JSONDecodeError:
            return None
        if not isinstance(sessions, list):
            return None

        resolved_cwd = str(Path(working_directory).expanduser().resolve())
        matches = [
            session
            for session in sessions
            if isinstance(session, dict)
            and session.get("working_directory") == resolved_cwd
            and session_tag in str(session.get("title", ""))
        ]
        if not matches:
            return None

        matches.sort(key=lambda session: int(session.get("last_activity_at", 0)), reverse=True)
        session_id = matches[0].get("id")
        return session_id if isinstance(session_id, str) and session_id else None

    def _extract_content(self, output: str, result_token: str) -> str | None:
        """Extract the marked payload from Devin CLI output."""
        start_marker = re.escape(self._start_marker(result_token))
        end_marker = re.escape(self._end_marker(result_token))
        match = re.search(
            rf"{start_marker}\s*(.*?)\s*{end_marker}",
            output,
            flags=re.DOTALL,
        )
        if not match:
            return None
        return match.group(1).strip()

    def _normalize_output(self, output: str) -> str:
        """Strip ANSI escapes and control characters from CLI output."""
        normalized = _ANSI_ESCAPE_RE.sub("", output)
        normalized = normalized.replace("\r", "")
        normalized = _CONTROL_RE.sub("", normalized)
        return normalized

    def _start_marker(self, result_token: str) -> str:
        return f"[[OUROBOROS_RESULT_BEGIN:{result_token}]]"

    def _end_marker(self, result_token: str) -> str:
        return f"[[OUROBOROS_RESULT_END:{result_token}]]"


__all__ = [
    "DevinCLIBackend",
    "DevinRunResult",
    "build_conversation_prompt",
    "build_permissions",
    "normalize_model_name",
    "normalize_permission_mode",
]
