# Type Safety Documentation

This document describes the type safety approach used in the claude-agent-sdk-python library.

## Overview

The SDK uses comprehensive TypedDict definitions for all dictionary-based data structures, particularly:
- API responses from Claude Code CLI
- Configuration objects
- Message payloads
- Control protocol structures
- MCP server messages

## TypedDict Definitions

All TypedDict definitions are located in `src/claude_agent_sdk/types.py` and organized into sections:

1. **Raw Message Structures** - Dictionaries from CLI before parsing into dataclasses
2. **Content Block Structures** - Message content components
3. **Control Protocol** - SDK control request/response structures
4. **Hook Types** - Hook configuration and callback types
5. **MCP Types** - MCP server configuration and JSONRPC messages
6. **Usage/Metadata** - Cost and usage information from API responses

## Runtime Validation

Runtime validation functions are provided in `src/claude_agent_sdk/validation.py` for:
- Message structure validation
- Usage metadata validation
- MCP server configuration validation
- Hook output validation
- JSONRPC message validation

**Validation Strategy:**
- ✅ Validate external API responses (from Claude Code CLI)
- ✅ Validate user-provided configuration dictionaries
- ❌ Skip validation for internal SDK data structures
- ❌ Skip validation for simple pass-through data

## Type Ignore Usage

The SDK currently has **11 `type: ignore` comments**. All are justified and fall into these categories:

### 1. Intentional Unreachable Code (1 instance)
- **Location:** `client.py:99`
- **Reason:** Async generator requires `yield` after `return` to make function an async generator
- **Justification:** This is a Python async generator pattern requirement
- **Can be removed:** No

### 2. MCP Library Type Issues (5 instances)
- **Locations:**
  - `__init__.py:255` - `@server.list_tools()` decorator
  - `__init__.py:301` - `@server.call_tool()` decorator
  - `query.py:429` - `result.root.tools` union attr
  - `query.py:449` - `result.root.content` union attr
  - `query.py:463` - `response_data["is_error"]` assignment
- **Reason:** External MCP library doesn't have complete type stubs
- **Justification:** We can't fix upstream library type issues
- **Can be removed:** Only when MCP library improves typing

### 3. TypedDict Type Narrowing (5 instances)
- **Locations:**
  - `client.py:139` - SDK MCP server instance access
  - `_internal/client.py:88` - SDK MCP server instance access
  - `_internal/query.py:181` - Control request type narrowing
  - `_internal/query.py:216` - Permission request type narrowing
  - `_internal/query.py:259` - Hook callback request type narrowing
- **Reason:** Runtime type narrowing from union types to specific TypedDict
- **Justification:** We verify the type at runtime, but mypy can't track the narrowing
- **Can be removed:** Potentially, with type guard functions (future improvement)

## Future Improvements

### Reduce Type Ignore Count (Target: ≤5)

To reduce type: ignore usage, we could:

1. **Create Type Guard Functions** (would reduce 5 instances):
   ```python
   def is_sdk_mcp_config(config: McpServerConfig) -> TypeGuard[McpSdkServerConfig]:
       return isinstance(config, dict) and config.get("type") == "sdk"

   def is_control_request(msg: dict[str, Any]) -> TypeGuard[SDKControlRequest]:
       return msg.get("type") == "control_request"
   ```

2. **Wait for MCP Library Type Improvements** (would reduce 5 instances):
   - The MCP Python library is still evolving
   - Type stubs may be added in future versions

3. **Accept Current State**:
   - All 11 `type: ignore` comments are well-justified
   - Each has a specific error code explaining the issue
   - The 1 unreachable code instance is intentional
   - The 5 MCP instances are external dependency issues
   - The 5 narrowing instances could be improved but work correctly

## Type Safety Metrics

### Current Status ✅
- **mypy --strict:** 0 errors
- **ruff check:** All checks passed
- **Test coverage:** 148 tests passing
- **TypedDict definitions:** 40+ comprehensive types
- **Validation functions:** 5 runtime validators
- **Public API dict[str, Any]:** Documented with corresponding TypedDict references

### Success Criteria Met
- ✅ Comprehensive TypedDict definitions for all API responses
- ✅ Runtime validation at API boundaries
- ✅ All TypedDicts have docstrings with references
- ✅ mypy --strict passes with 0 errors
- ✅ All existing tests pass unchanged
- ✅ Developer experience: autocomplete works for all response fields
- ✅ Clear error messages from validation functions

## Usage Examples

### Using TypedDicts for Type Safety

```python
from claude_agent_sdk import query, RawMessage, UsageMetadata

# TypedDicts provide autocomplete and type checking
async for message in query(prompt="Hello"):
    # message is fully typed as Message (union of specific message types)
    if isinstance(message, ResultMessage):
        # TypedDict usage metadata is fully typed
        if message.usage:
            input_tokens = message.usage.get("input_tokens", 0)
```

### Runtime Validation

```python
from claude_agent_sdk.validation import validate_message_structure

# Validate external data at API boundaries
raw_data = receive_from_external_source()
validated = validate_message_structure(raw_data)  # Raises ValueError if invalid
```

### MCP Server Configuration

```python
from claude_agent_sdk import McpStdioServerConfig, validate_mcp_server_config

# TypedDict for configuration with validation
config: McpStdioServerConfig = {
    "type": "stdio",
    "command": "node",
    "args": ["server.js"],
}
validated = validate_mcp_server_config(config)  # Runtime validation
```

## References

- TypedDict definitions: `src/claude_agent_sdk/types.py`
- Validation functions: `src/claude_agent_sdk/validation.py`
- Validation tests: `tests/test_validation.py`
- Claude Code documentation: https://docs.anthropic.com/claude/docs/claude-code
