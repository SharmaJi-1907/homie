from datetime import date

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from sqlmodel import Session, delete, select, update

from app.api.schemas import (
    Kind,
    NodeDetail,
    NodeRead,
    NodeUpdate,
    history_read,
    join_tags,
    node_read,
    split_tags,
)
from app.config import Settings
from app.db.models import CREATED, HOLDER_KINDS, ITEM, KINDS, MOVED, History, Node, utcnow
from app.db.queries import Tree, last_seen, load_tree, search_nodes
from app.db.session import get_session
from app.photos import delete_photo, save_photo

router = APIRouter(prefix="/api/nodes", tags=["nodes"])


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


# --- checks -------------------------------------------------------------------


def _get(node_id: int, session: Session) -> Node:
    node = session.get(Node, node_id)
    if node is None:
        raise HTTPException(404, "That was not found. It may have been deleted.")
    return node


def _check_parent(parent_id: int | None, session: Session) -> None:
    """A parent must exist and be able to hold things."""
    if parent_id is None:
        return
    parent = session.get(Node, parent_id)
    if parent is None:
        raise HTTPException(404, "That place or box was not found.")
    if parent.kind not in HOLDER_KINDS:
        raise HTTPException(409, "Things can only be kept inside a place or a box.")


def _check_not_inside_itself(node_id: int, parent_id: int | None, tree: Tree) -> None:
    if parent_id is not None and (parent_id == node_id or parent_id in tree.descendants(node_id)):
        raise HTTPException(409, "Something cannot be put inside itself, or inside what it holds.")


def _clean_name(raw: str) -> str:
    name = raw.strip()
    if not name:
        raise HTTPException(422, "The name cannot be blank.")
    return name


def _optional_int(raw: str, field: str) -> int | None:
    """HTML forms send '' for an empty field."""
    if not raw.strip():
        return None
    try:
        return int(raw)
    except ValueError:
        raise HTTPException(422, f"{field} must be a whole number.") from None


def _optional_date(raw: str, field: str) -> date | None:
    if not raw.strip():
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        raise HTTPException(422, f"{field} must be a date like 2026-12-31.") from None


# --- helpers --------------------------------------------------------------------


def _record(node: Node, event: str, tree: Tree, session: Session) -> None:
    """Add a history row. `tree` must already contain the node's parent."""
    location = tree.path(node.parent_id) if node.parent_id is not None else ""
    session.add(History(node_id=node.id, event=event, parent_id=node.parent_id, location=location))


def _detail(node: Node, session: Session) -> NodeDetail:
    rows = session.exec(
        select(History)
        .where(History.node_id == node.id)
        .order_by(History.timestamp.desc(), History.id.desc())
    ).all()
    seen = rows[0].timestamp if rows else node.created
    base = node_read(node, load_tree(session), seen)
    return NodeDetail(**base.model_dump(), history=[history_read(row) for row in rows])


def _clean_changes(changes: dict) -> dict:
    for required in ("name", "kind", "qty"):
        if required in changes and changes[required] is None:
            raise HTTPException(422, f"{required} cannot be empty.")
    if "name" in changes:
        changes["name"] = _clean_name(changes["name"])
    for field in ("notes", "category"):
        if field in changes:
            changes[field] = (changes[field] or "").strip()
    if "tags" in changes:
        changes["tags"] = join_tags(changes["tags"] or [])
    return changes


# --- endpoints ------------------------------------------------------------------


@router.post("", response_model=NodeDetail, status_code=201)
async def create_node(
    name: str = Form(...),
    kind: str = Form(ITEM),
    parent_id: str = Form(""),
    notes: str = Form(""),
    category: str = Form(""),
    tags: str = Form(""),
    qty: str = Form("1"),
    expiry: str = Form(""),
    photo: UploadFile | None = File(None),
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
):
    """Add a place, a box or a thing. Sent as a form because it can carry a photo."""
    if kind not in KINDS:
        raise HTTPException(422, "kind must be place, container or item.")
    quantity = _optional_int(qty, "qty")
    if quantity is not None and quantity < 0:
        raise HTTPException(422, "qty cannot be negative.")
    node = Node(
        kind=kind,
        name=_clean_name(name),
        parent_id=_optional_int(parent_id, "parent_id"),
        notes=notes.strip(),
        category=category.strip(),
        tags=",".join(split_tags(tags)),
        qty=1 if quantity is None else quantity,
        expiry=_optional_date(expiry, "expiry"),
    )
    _check_parent(node.parent_id, session)
    if photo is not None and photo.filename:
        node.photo_path = await save_photo(photo, settings)
    try:
        session.add(node)
        session.flush()
        _record(node, CREATED, load_tree(session), session)
        session.commit()
    except Exception:
        delete_photo(node.photo_path, settings)
        raise
    session.refresh(node)
    return _detail(node, session)


@router.get("", response_model=list[NodeRead])
def list_nodes(
    q: str = "",
    kind: list[Kind] | None = Query(None),
    inside: int | None = None,
    category: str | None = None,
    sort: str = Query("recent", pattern="^(recent|path)$"),
    session: Session = Depends(get_session),
):
    """List or search. `q` matches name, tags, category, notes and location."""
    tree = load_tree(session)
    if inside is not None and inside not in tree.names:
        raise HTTPException(404, "That place or box was not found.")
    seen = last_seen(session)
    nodes = search_nodes(session, tree, q, kind, inside, category, sort)
    return [node_read(node, tree, seen.get(node.id, node.created)) for node in nodes]


@router.get("/{node_id}", response_model=NodeDetail)
def get_node(node_id: int, session: Session = Depends(get_session)):
    return _detail(_get(node_id, session), session)


@router.patch("/{node_id}", response_model=NodeDetail)
def update_node(node_id: int, body: NodeUpdate, session: Session = Depends(get_session)):
    """Edit a node. Changing `parent_id` moves it, with everything inside it."""
    node = _get(node_id, session)
    changes = _clean_changes(body.model_dump(exclude_unset=True))
    tree = load_tree(session)
    moved = "parent_id" in changes and changes["parent_id"] != node.parent_id
    if moved:
        _check_parent(changes["parent_id"], session)
        _check_not_inside_itself(node.id, changes["parent_id"], tree)
    if changes.get("kind") == ITEM and tree.child_count(node.id):
        raise HTTPException(409, "This still has things inside it, so it cannot become an item.")
    for field, value in changes.items():
        setattr(node, field, value)
    node.updated = utcnow()
    if moved:
        _record(node, MOVED, tree, session)
    session.add(node)
    session.commit()
    session.refresh(node)
    return _detail(node, session)


@router.delete("/{node_id}", status_code=204)
def delete_node(
    node_id: int,
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
):
    node = _get(node_id, session)
    if session.exec(select(Node.id).where(Node.parent_id == node_id)).first() is not None:
        raise HTTPException(409, "This still has things inside it. Move them first.")
    photo = node.photo_path
    session.exec(delete(History).where(History.node_id == node_id))
    # Other things' history keeps its location text; only the link to this node goes.
    session.exec(update(History).where(History.parent_id == node_id).values(parent_id=None))
    session.delete(node)
    session.commit()
    delete_photo(photo, settings)
