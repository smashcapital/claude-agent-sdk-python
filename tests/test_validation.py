"""Tests for validation module."""

import pytest

from claude_agent_sdk.validation import (
    validate_hook_output,
    validate_jsonrpc_message,
    validate_mcp_server_config,
    validate_message_structure,
    validate_usage_metadata,
)


class TestMessageValidation:
    """Test message structure validation."""

    def test_validate_user_message(self) -> None:
        """Valid user message passes validation."""
        message = {
            "type": "user",
            "message": {"role": "user", "content": "Hello"},
        }
        result = validate_message_structure(message)
        assert result == message

    def test_validate_assistant_message(self) -> None:
        """Valid assistant message passes validation."""
        message = {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": "Hello"}],
                "model": "claude-3-5-sonnet-20241022",
            },
        }
        result = validate_message_structure(message)
        assert result == message

    def test_validate_result_message(self) -> None:
        """Valid result message passes validation."""
        message = {
            "type": "result",
            "subtype": "success",
            "duration_ms": 1000,
            "duration_api_ms": 500,
            "is_error": False,
            "num_turns": 1,
            "session_id": "test",
        }
        result = validate_message_structure(message)
        assert result == message

    def test_validate_stream_event(self) -> None:
        """Valid stream event passes validation."""
        message = {
            "type": "stream_event",
            "uuid": "123",
            "session_id": "test",
            "event": {"type": "message_start"},
        }
        result = validate_message_structure(message)
        assert result == message

    def test_validate_system_message(self) -> None:
        """Valid system message passes validation."""
        message = {
            "type": "system",
            "subtype": "info",
            "data": {"key": "value"},
        }
        result = validate_message_structure(message)
        assert result == message

    def test_invalid_message_not_dict(self) -> None:
        """Non-dict raises ValueError."""
        with pytest.raises(ValueError, match="expected dict"):
            validate_message_structure("not a dict")  # type: ignore[arg-type]

    def test_invalid_message_missing_type(self) -> None:
        """Message without type field raises ValueError."""
        with pytest.raises(ValueError, match="missing 'type' field"):
            validate_message_structure({})

    def test_invalid_user_message_missing_message(self) -> None:
        """User message without message field raises ValueError."""
        with pytest.raises(ValueError, match="missing 'message' field"):
            validate_message_structure({"type": "user"})

    def test_invalid_result_message_missing_field(self) -> None:
        """Result message missing required field raises ValueError."""
        with pytest.raises(ValueError, match="missing.*field"):
            validate_message_structure(
                {
                    "type": "result",
                    "subtype": "success",
                    # Missing other required fields
                }
            )


class TestUsageMetadataValidation:
    """Test usage metadata validation."""

    def test_validate_valid_usage(self) -> None:
        """Valid usage metadata passes validation."""
        usage = {
            "input_tokens": 100,
            "output_tokens": 50,
        }
        result = validate_usage_metadata(usage)
        assert result == usage

    def test_validate_usage_with_cache(self) -> None:
        """Usage metadata with cache fields passes validation."""
        usage = {
            "input_tokens": 100,
            "output_tokens": 50,
            "cache_creation_input_tokens": 10,
            "cache_read_input_tokens": 5,
        }
        result = validate_usage_metadata(usage)
        assert result == usage

    def test_invalid_usage_not_dict(self) -> None:
        """Non-dict raises ValueError."""
        with pytest.raises(ValueError, match="expected dict"):
            validate_usage_metadata("not a dict")  # type: ignore[arg-type]


class TestMCPServerConfigValidation:
    """Test MCP server configuration validation."""

    def test_validate_stdio_config(self) -> None:
        """Valid stdio config passes validation."""
        config = {
            "type": "stdio",
            "command": "node",
            "args": ["server.js"],
        }
        result = validate_mcp_server_config(config)
        assert result == config

    def test_validate_stdio_config_implicit(self) -> None:
        """Stdio config without explicit type passes validation."""
        config = {
            "command": "node",
            "args": ["server.js"],
        }
        result = validate_mcp_server_config(config)
        assert result == config

    def test_validate_sse_config(self) -> None:
        """Valid SSE config passes validation."""
        config = {
            "type": "sse",
            "url": "https://example.com/mcp",
        }
        result = validate_mcp_server_config(config)
        assert result == config

    def test_validate_http_config(self) -> None:
        """Valid HTTP config passes validation."""
        config = {
            "type": "http",
            "url": "https://example.com/mcp",
        }
        result = validate_mcp_server_config(config)
        assert result == config

    def test_validate_sdk_config(self) -> None:
        """Valid SDK config passes validation."""
        from mcp.server import Server

        server = Server("test")
        config = {
            "type": "sdk",
            "name": "test-server",
            "instance": server,
        }
        result = validate_mcp_server_config(config)
        assert result == config

    def test_invalid_stdio_missing_command(self) -> None:
        """Stdio config without command raises ValueError."""
        with pytest.raises(ValueError, match="missing required 'command' field"):
            validate_mcp_server_config({"type": "stdio"})

    def test_invalid_sse_missing_url(self) -> None:
        """SSE config without URL raises ValueError."""
        with pytest.raises(ValueError, match="missing required 'url' field"):
            validate_mcp_server_config({"type": "sse"})

    def test_invalid_sdk_missing_instance(self) -> None:
        """SDK config without instance raises ValueError."""
        with pytest.raises(ValueError, match="missing required 'instance' field"):
            validate_mcp_server_config({"type": "sdk", "name": "test"})

    def test_invalid_unknown_type(self) -> None:
        """Unknown server type raises ValueError."""
        with pytest.raises(ValueError, match="Unknown MCP server type"):
            validate_mcp_server_config({"type": "invalid"})


class TestHookOutputValidation:
    """Test hook output validation."""

    def test_validate_simple_hook_output(self) -> None:
        """Valid hook output passes validation."""
        output = {
            "continue_": True,
            "suppressOutput": False,
        }
        result = validate_hook_output(output)
        assert result == output

    def test_validate_hook_output_with_decision(self) -> None:
        """Hook output with decision field passes validation."""
        output = {
            "decision": "block",
            "systemMessage": "Not allowed",
        }
        result = validate_hook_output(output)
        assert result == output

    def test_invalid_hook_output_not_dict(self) -> None:
        """Non-dict raises ValueError."""
        with pytest.raises(ValueError, match="expected dict"):
            validate_hook_output("not a dict")  # type: ignore[arg-type]


class TestJSONRPCValidation:
    """Test JSONRPC message validation."""

    def test_validate_jsonrpc_request(self) -> None:
        """Valid JSONRPC request passes validation."""
        message = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {},
            "id": 1,
        }
        result = validate_jsonrpc_message(message)
        assert result == message

    def test_validate_jsonrpc_success_response(self) -> None:
        """Valid JSONRPC success response passes validation."""
        message = {
            "jsonrpc": "2.0",
            "result": {"status": "ok"},
            "id": 1,
        }
        result = validate_jsonrpc_message(message)
        assert result == message

    def test_validate_jsonrpc_error_response(self) -> None:
        """Valid JSONRPC error response passes validation."""
        message = {
            "jsonrpc": "2.0",
            "error": {"code": -32601, "message": "Method not found"},
            "id": 1,
        }
        result = validate_jsonrpc_message(message)
        assert result == message

    def test_invalid_jsonrpc_missing_version(self) -> None:
        """JSONRPC message without version raises ValueError."""
        with pytest.raises(ValueError, match="missing 'jsonrpc' field"):
            validate_jsonrpc_message({"method": "test"})

    def test_invalid_jsonrpc_wrong_version(self) -> None:
        """JSONRPC message with wrong version raises ValueError."""
        with pytest.raises(ValueError, match="Invalid JSONRPC version"):
            validate_jsonrpc_message({"jsonrpc": "1.0", "method": "test"})

    def test_invalid_jsonrpc_missing_method_and_result(self) -> None:
        """JSONRPC message without method or result raises ValueError."""
        with pytest.raises(ValueError, match="must have either 'method' or 'result'"):
            validate_jsonrpc_message({"jsonrpc": "2.0", "id": 1})

    def test_invalid_jsonrpc_not_dict(self) -> None:
        """Non-dict raises ValueError."""
        with pytest.raises(ValueError, match="expected dict"):
            validate_jsonrpc_message("not a dict")  # type: ignore[arg-type]
