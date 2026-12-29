from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams
from config.settings import settings


def get_catalog_toolsets() -> list[McpToolset]:
    """Connects to an enterprise remote HTTP/SSE MCP server if configured."""
    if not settings.mcp_sse_url:
        return []
    return [
        McpToolset(
            connection_params=SseConnectionParams(url=settings.mcp_sse_url),
        )
    ]
