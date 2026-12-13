
from datetime import datetime, timezone
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, ConfigDict


class ToolResult(BaseModel):
    """Standard response returned by a hardware tool."""

    model_config = ConfigDict(extra="allow")

    status: Literal["success", "error"]
    tool: Optional[str] = None
    data: Optional[dict[str, Any]] = None
    message: Optional[str] = None


class HardwareSnapshot(BaseModel):
    """Standard structure for collected hardware information."""

    model_config = ConfigDict(extra="allow")

    collected_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    tools: dict[str, ToolResult] = Field(default_factory=dict)


def validate_hardware_snapshot(raw_data: dict) -> dict:
    """Validate hardware information and return JSON-compatible data."""

    snapshot = HardwareSnapshot.model_validate({
        "tools": raw_data
    })

    return snapshot.model_dump(mode="json")
