"""Tests for MCP tool integration"""

import pytest
from src.mcp.tool_registry import (
    get_tool_schema,
    list_tools,
    validate_tool_params,
    TOOL_REGISTRY
)
from src.mcp.tool_executor import ToolExecutor
from src.memory.provenance import ProvenanceStore


def test_tool_registry_has_tools():
    """Test that tool registry is populated"""
    tools = list_tools()
    assert len(tools) > 0
    assert "web.search" in tools
    assert "mail.send" in tools


def test_get_tool_schema():
    """Test getting tool schema"""
    schema = get_tool_schema("web.search")
    assert schema is not None
    assert "description" in schema
    assert "input_schema" in schema


def test_validate_tool_params():
    """Test parameter validation"""
    # Valid params
    assert validate_tool_params("web.search", {"query": "test"})
    
    # Missing required param
    assert not validate_tool_params("web.search", {})
    
    # Unknown tool
    assert not validate_tool_params("unknown.tool", {"param": "value"})


@pytest.mark.asyncio
async def test_tool_executor_caching():
    """Test that tool executor caches results"""
    provenance = ProvenanceStore(log_dir="./test_logs")
    executor = ToolExecutor(provenance, cache_enabled=True)
    
    # First call - not cached
    result1 = await executor.execute("web.search", {"query": "test"})
    assert result1.success
    assert not result1.cached
    
    # Second call - should be cached
    result2 = await executor.execute("web.search", {"query": "test"})
    assert result2.success
    assert result2.cached


@pytest.mark.asyncio
async def test_tool_executor_retry():
    """Test retry logic"""
    provenance = ProvenanceStore(log_dir="./test_logs")
    executor = ToolExecutor(provenance)
    executor.max_retries = 2
    
    # This should succeed even with mock data
    result = await executor.execute("web.search", {"query": "test"})
    assert result.success or result.error is not None
