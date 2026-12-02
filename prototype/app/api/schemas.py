from datetime import UTC, date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.db.models import History, Node
from app.db.queries import Tree

Kind = Literal["place", "container", "item"]


def iso(moment: datetime) -> str:
    """Send a time as UTC with a trailing Z. A time without a timezone is taken as UTC."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def split_tags(raw: str) -> list[str]:
    """'Blue, Winter ,blue' -> ['blue', 'winter']"""
    seen: dict[str, None] = {}
    for tag in raw.split(","):
        if cleaned := tag.strip().lower():
            seen.setdefault(cleaned)
    return list(seen)


def join_tags(tags: list[str]) -> str:
    return ",".join(split_tags(",".join(tags)))


class NodeUpdate(BaseModel):
    """Fields that PATCH may change. Unknown fields are rejected, so typos are not ignored."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    kind: Kind | None = None
    parent_id: int | None = None
    notes: str | None = Field(default=None, max_length=2000)
    tags: list[str] | None = None
    category: str | None = Field(default=None, max_length=50)
    qty: int | None = Field(default=None, ge=0)
    expiry: date | None = None


class HistoryRead(BaseModel):
    event: str
    parent_id: int | None
    location: str
    timestamp: str


class NodeRead(BaseModel):
    id: int
    kind: str
    name: str
    parent_id: int | None
    location: str
    path: str
    notes: str
    tags: list[str]
    category: str
    photo_url: str | None
    qty: int
    expiry: date | None
    child_count: int
    last_seen: str
    created: str
    updated: str


class NodeDetail(NodeRead):
    history: list[HistoryRead]


def node_read(node: Node, tree: Tree, seen: datetime) -> NodeRead:
    return NodeRead(
        id=node.id,
        kind=node.kind,
        name=node.name,
        parent_id=node.parent_id,
        location=tree.location(node.id),
        path=tree.path(node.id),
        notes=node.notes,
        tags=split_tags(node.tags),
        category=node.category,
        photo_url=f"/photos/{node.photo_path}" if node.photo_path else None,
        qty=node.qty,
        expiry=node.expiry,
        child_count=tree.child_count(node.id),
        last_seen=iso(seen),
        created=iso(node.created),
        updated=iso(node.updated),
    )


def history_read(row: History) -> HistoryRead:
    return HistoryRead(
        event=row.event,
        parent_id=row.parent_id,
        location=row.location,
        timestamp=iso(row.timestamp),
    )
