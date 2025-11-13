"""Runtime validation helpers for external data structures.

This module provides validation functions for data received from external sources
(e.g., Claude Code CLI API responses, user-provided configurations). These functions
verify that the data matches expected TypedDict structures before processing.

Validation Strategy:
- ✅ Validate external API responses (from Claude Code CLI)
- ✅ Validate user-provided configuration dictionaries
- ❌ Skip validation for internal SDK data structures (trust our own code)
- ❌ Skip validation for simple pass-through data

When to use:
- At API boundaries where data enters the SDK
- When parsing CLI output into typed structures
- When accepting user configuration

When NOT to use:
- For data created within the SDK
- For data passed between internal SDK modules
- When performance is critical and data is already validated
"""

from typing import Any


def validate_message_structure(data: dict[str, Any]) -> dict[str, Any]:
    """Validate basic message structure from CLI output.

    Args:
        data: Raw message dictionary from CLI output

    Returns:
        The validated data (same dict, runtime checked)

    Raises:
        ValueError: If message structure is invalid

    Example:
        >>> raw_msg = {"type": "user", "message": {...}}
        >>> validated = validate_message_structure(raw_msg)
        >>> # Now we know it has required fields
    """
    if not isinstance(data, dict):
        raise ValueError(f"Invalid message: expected dict, got {type(data).__name__}")

    if "type" not in data:
        raise ValueError("Invalid message: missing 'type' field")

    message_type = data["type"]

    # Validate based on message type
    if message_type in ("user", "assistant"):
        if "message" not in data:
            raise ValueError(f"Invalid {message_type} message: missing 'message' field")
        if not isinstance(data["message"], dict):
            raise ValueError(
                f"Invalid {message_type} message: 'message' must be a dict"
            )

    elif message_type == "result":
        # Validate required result fields
        required_fields = [
            "subtype",
            "duration_ms",
            "duration_api_ms",
            "is_error",
            "num_turns",
            "session_id",
        ]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Invalid result message: missing '{field}' field")

    elif message_type == "stream_event":
        # Validate stream event fields
        required_fields = ["uuid", "session_id", "event"]
        for field in required_fields:
            if field not in data:
                raise ValueError(
                    f"Invalid stream_event message: missing '{field}' field"
                )

    elif message_type == "system":
        if "subtype" not in data:
            raise ValueError("Invalid system message: missing 'subtype' field")

    return data


def validate_usage_metadata(usage: dict[str, Any]) -> dict[str, Any]:
    """Validate usage metadata structure.

    Args:
        usage: Usage metadata dict from API response

    Returns:
        The validated usage dict

    Raises:
        ValueError: If usage structure is invalid

    Example:
        >>> usage = {"input_tokens": 100, "output_tokens": 50}
        >>> validated = validate_usage_metadata(usage)
    """
    if not isinstance(usage, dict):
        raise ValueError(f"Invalid usage: expected dict, got {type(usage).__name__}")

    # Usage metadata is mostly optional, just verify it's a dict
    # The specific fields are documented in UsageMetadata TypedDict
    return usage


def validate_mcp_server_config(config: dict[str, Any]) -> dict[str, Any]:
    """Validate MCP server configuration structure.

    Args:
        config: MCP server configuration dict

    Returns:
        The validated config dict

    Raises:
        ValueError: If configuration is invalid

    Example:
        >>> config = {"type": "stdio", "command": "node", "args": ["server.js"]}
        >>> validated = validate_mcp_server_config(config)
    """
    if not isinstance(config, dict):
        raise ValueError(
            f"Invalid MCP config: expected dict, got {type(config).__name__}"
        )

    server_type = config.get("type", "stdio")  # Default to stdio for backward compat

    if server_type == "stdio":
        if "command" not in config:
            raise ValueError("MCP stdio config missing required 'command' field")

    elif server_type == "sse":
        if "url" not in config:
            raise ValueError("MCP SSE config missing required 'url' field")

    elif server_type == "http":
        if "url" not in config:
            raise ValueError("MCP HTTP config missing required 'url' field")

    elif server_type == "sdk":
        if "name" not in config:
            raise ValueError("MCP SDK config missing required 'name' field")
        if "instance" not in config:
            raise ValueError("MCP SDK config missing required 'instance' field")

    else:
        raise ValueError(f"Unknown MCP server type: {server_type}")

    return config


def validate_hook_output(output: dict[str, Any]) -> dict[str, Any]:
    """Validate hook callback output structure.

    Args:
        output: Hook output dict from user callback

    Returns:
        The validated output dict

    Raises:
        ValueError: If output structure is invalid

    Example:
        >>> output = {"continue_": True, "suppressOutput": False}
        >>> validated = validate_hook_output(output)
    """
    if not isinstance(output, dict):
        raise ValueError(
            f"Invalid hook output: expected dict, got {type(output).__name__}"
        )

    # Hook output can have various optional fields
    # The structure is documented in HookJSONOutput TypedDict
    # Just verify it's a dict - the CLI will validate specific fields

    return output


def validate_jsonrpc_message(message: dict[str, Any]) -> dict[str, Any]:
    """Validate JSONRPC message structure.

    Args:
        message: JSONRPC message dict

    Returns:
        The validated message dict

    Raises:
        ValueError: If message is not valid JSONRPC

    Example:
        >>> msg = {"jsonrpc": "2.0", "method": "initialize", "id": 1}
        >>> validated = validate_jsonrpc_message(msg)
    """
    if not isinstance(message, dict):
        raise ValueError(
            f"Invalid JSONRPC message: expected dict, got {type(message).__name__}"
        )

    if "jsonrpc" not in message:
        raise ValueError("Invalid JSONRPC message: missing 'jsonrpc' field")

    if message["jsonrpc"] != "2.0":
        raise ValueError(
            f"Invalid JSONRPC version: expected '2.0', got '{message['jsonrpc']}'"
        )

    # Check if it's a request (has method) or response (has result/error)
    is_request = "method" in message
    is_response = "result" in message or "error" in message

    if not is_request and not is_response:
        raise ValueError(
            "Invalid JSONRPC message: must have either 'method' or 'result'/'error'"
        )

    return message
