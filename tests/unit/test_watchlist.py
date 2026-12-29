from types import SimpleNamespace
from critics_cut.tools.watchlist import add_to_watchlist, get_watchlist, remove_from_watchlist

def test_watchlist_crud_and_rating() -> None:
    ctx = SimpleNamespace(state={"user_id": "test_user", "watchlist": []})

    # Add item with personal rating
    added = add_to_watchlist(
        title="Dune: Part Two",
        year=2024,
        status="completed",
        rating=9.5,
        tool_context=ctx,
    )
    assert added["ok"] is True
    assert added["total_count"] == 1
    assert added["item"]["rating"] == 9.5

    # Read back
    fetched = get_watchlist(tool_context=ctx)
    assert fetched["count"] == 1
    assert fetched["items"][0]["title"] == "Dune: Part Two"

    # Remove item
    removed = remove_from_watchlist(title="Dune: Part Two", tool_context=ctx)
    assert removed["ok"] is True
    assert removed["total_count"] == 0
