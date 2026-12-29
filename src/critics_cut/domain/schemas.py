from datetime import datetime, timezone
from pydantic import BaseModel, Field, model_validator
from critics_cut.domain.enums import WatchStatus

class WatchlistItem(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    year: int | None = Field(default=None, ge=1888, le=2035)
    status: WatchStatus = WatchStatus.WANT_TO_WATCH
    rating: float | None = Field(default=None, ge=1.0, le=10.0)
    notes: str = Field(default="", max_length=500)
    added_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @model_validator(mode="after")
    def require_watched_before_rating(self) -> "WatchlistItem":
        if self.rating is not None and self.status == WatchStatus.WANT_TO_WATCH:
            raise ValueError("You must mark a movie as 'watching' or 'completed' before giving it a rating.")
        return self
