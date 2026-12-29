import json
from typing import Any
import redis
from google.adk.tools import ToolContext
from config.settings import settings
from critics_cut.domain.enums import WatchStatus
from critics_cut.domain.schemas import WatchlistItem

_redis_client = redis.from_url(settings.redis_url, decode_responses=True) if settings.redis_url else None

def _load_items(tool_context: ToolContext) -> list[dict[str, Any]]:
    user_id = tool_context.state.get("user_id", "default_user")
    if _redis_client:
        raw = _redis_client.get(f"watchlist:{user_id}")
        return json.loads(raw) if raw else []
    return list(tool_context.state.get("watchlist", []))

def _save_items(tool_context: ToolContext, items: list[dict[str, Any]]) -> None:
    user_id = tool_context.state.get("user_id", "default_user")
    tool_context.state["watchlist"] = items
    if _redis_client:
        _redis_client.set(f"watchlist:{user_id}", json.dumps(items))

def add_to_watchlist(
    title: str,
    tool_context: ToolContext,
    year: int | None = None,
    status: str = "want_to_watch",
    rating: float | None = None,
    notes: str = "",
) -> dict[str, Any]:
    """Add or update a movie/show in the user's persistent watchlist, including an optional personal rating (1.0-10.0)."""
    try:
        validated = WatchlistItem(
            title=title.strip(),
            year=year,
            status=WatchStatus(status),
            rating=rating,
            notes=notes,
        )
    except Exception as exc:
        return {"ok": False, "error": f"Validation failed: {exc}"}

    items = _load_items(tool_context)
    items = [i for i in items if i["title"].lower() != validated.title.lower()]
    items.append(validated.model_dump())
    _save_items(tool_context, items)
    return {"ok": True, "item": validated.model_dump(), "total_count": len(items)}

def get_watchlist(tool_context: ToolContext) -> dict[str, Any]:
    """Retrieve all items currently in the user's watchlist."""
    items = _load_items(tool_context)
    return {"ok": True, "count": len(items), "items": items}

def remove_from_watchlist(title: str, tool_context: ToolContext) -> dict[str, Any]:
    """Remove a movie/show from the user's watchlist by title."""
    items = _load_items(tool_context)
    filtered = [i for i in items if i["title"].lower() != title.strip().lower()]
    if len(filtered) == len(items):
        return {"ok": False, "error": f"'{title}' was not found in your watchlist."}
    _save_items(tool_context, filtered)
    return {"ok": True, "removed": title.strip(), "total_count": len(filtered)}
