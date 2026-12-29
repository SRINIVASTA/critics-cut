from datetime import datetime, timezone
from pydantic import BaseModel, Field
from critics_cut.domain.enums import WatchStatus

class WatchlistItem(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    year: int | None = Field(default=None, ge=1888, le=2035)
    status: WatchStatus = WatchStatus.WANT_TO_WATCH
    rating: float | None = Field(default=None, ge=1.0, le=10.0, description="User personal score out of 10")
    notes: str = Field(default="", max_length=500)
    added_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128)
    user_id: str = Field(..., min_length=1, max_length=128)
    message: str = Field(..., min_length=1, max_length=4000)
