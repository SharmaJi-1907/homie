from datetime import UTC, date, datetime

from sqlmodel import Field, SQLModel

# What a node is. Only places and containers can hold other nodes.
PLACE = "place"  # a fixed spot: room, cupboard, shelf
CONTAINER = "container"  # a holder that can itself be moved: box, trunk, bag
ITEM = "item"  # a belonging
KINDS = (PLACE, CONTAINER, ITEM)
HOLDER_KINDS = frozenset({PLACE, CONTAINER})

# History events.
CREATED = "created"
MOVED = "moved"


def utcnow() -> datetime:
    """The current time in UTC. SQLite stores it without a timezone marker."""
    return datetime.now(UTC)


class Node(SQLModel, table=True):
    """Anything in the home. Nodes form one tree: each points to what it is inside."""

    id: int | None = Field(default=None, primary_key=True)
    kind: str = Field(default=ITEM, index=True)
    name: str = Field(index=True)
    parent_id: int | None = Field(default=None, foreign_key="node.id", index=True)
    notes: str = ""  # for a box: what is inside
    tags: str = ""  # comma-separated, lower-case
    category: str = ""
    photo_path: str | None = None  # file name inside the photo directory
    qty: int = 1
    expiry: date | None = None
    created: datetime = Field(default_factory=utcnow)
    updated: datetime = Field(default_factory=utcnow)


class History(SQLModel, table=True):
    """One row each time a node is put somewhere. The newest row is 'last seen'."""

    id: int | None = Field(default=None, primary_key=True)
    node_id: int = Field(foreign_key="node.id", index=True)
    event: str
    parent_id: int | None = Field(default=None, foreign_key="node.id")
    # Snapshot of the full location at the time, so history survives renames and deletes.
    location: str = ""
    timestamp: datetime = Field(default_factory=utcnow)
