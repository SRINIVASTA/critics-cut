from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, SseServerParams
from config.settings import settings


def get_catalog_toolsets() -> list[MCPToolset]:
    """Connects to an enterprise remote HTTP/SSE MCP server if configured."""
    if not settings.mcp_sse_url:
        return []
    return [
        MCPToolset(
            connection_params=SseServerParams(url=settings.mcp_sse_url),
        )
    ]
