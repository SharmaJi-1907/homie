"""Read helpers: the node tree, locations and search."""

from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime

from sqlalchemy import func, or_
from sqlmodel import Session, select

from app.db.models import History, Node

SEPARATOR = " > "

# Words people type around the thing they are looking for ("where is my ...",
# "mera ... kaha hai"). Dropped so they don't have to match anything.
STOP_WORDS = frozenset(
    "a an the my our is are was did do i we it where what which put keep kept "
    "in on at of find show me "
    "kaha kahan kahaan hai mera meri mere "
    "कहाँ कहां कहा है मेरा मेरी मेरे".split()
)
PUNCTUATION = ".,?!;:'\"()।"


class Tree:
    """A snapshot of the whole tree: names and parents, for locations and nesting checks."""

    def __init__(self, rows: Iterable[tuple[int, str, int | None]]):
        self.names: dict[int, str] = {}
        self.parents: dict[int, int | None] = {}
        self.children: dict[int | None, list[int]] = defaultdict(list)
        for node_id, name, parent_id in rows:
            self.names[node_id] = name
            self.parents[node_id] = parent_id
            self.children[parent_id].append(node_id)

    def ancestors(self, node_id: int) -> list[int]:
        """Ids of everything this node is inside, outermost first."""
        chain: list[int] = []
        current = self.parents.get(node_id)
        while current is not None and current in self.names and current not in chain:
            chain.append(current)
            current = self.parents.get(current)
        return list(reversed(chain))

    def location(self, node_id: int) -> str:
        """Where the node is: 'Bedroom > Cupboard'. Empty when it is not inside anything."""
        return SEPARATOR.join(self.names[a] for a in self.ancestors(node_id))

    def path(self, node_id: int) -> str:
        """The location plus the node's own name."""
        names = [self.names[a] for a in self.ancestors(node_id)]
        return SEPARATOR.join([*names, self.names[node_id]])

    def descendants(self, node_id: int) -> set[int]:
        """Everything inside the node, at any depth. Not the node itself."""
        found: set[int] = set()
        todo = list(self.children.get(node_id, []))
        while todo:
            current = todo.pop()
            if current not in found and current != node_id:
                found.add(current)
                todo.extend(self.children.get(current, []))
        return found

    def child_count(self, node_id: int) -> int:
        return len(self.children.get(node_id, []))


def load_tree(session: Session) -> Tree:
    return Tree(session.exec(select(Node.id, Node.name, Node.parent_id)).all())


def last_seen(session: Session) -> dict[int, datetime]:
    """When each node was last put somewhere."""
    rows = session.exec(
        select(History.node_id, func.max(History.timestamp)).group_by(History.node_id)
    ).all()
    return dict(rows)


def search_terms(query: str) -> list[str]:
    words = [w.strip(PUNCTUATION) for w in query.lower().split()]
    return [w for w in words if w and w not in STOP_WORDS]


def _variants(term: str) -> set[str]:
    """Let 'jackets' also match 'jacket'."""
    if len(term) > 3 and term.endswith("s"):
        return {term, term[:-1]}
    return {term}


def search_nodes(
    session: Session,
    tree: Tree,
    query: str = "",
    kinds: list[str] | None = None,
    inside: int | None = None,
    category: str | None = None,
    sort: str = "recent",
) -> list[Node]:
    """Nodes whose name, tags, category, notes or location contain every search term."""
    statement = select(Node)
    terms = search_terms(query)
    if terms:
        locations = {node_id: tree.location(node_id).lower() for node_id in tree.names}
        for term in terms:
            statement = statement.where(_term_filter(term, locations))
    if kinds:
        statement = statement.where(Node.kind.in_(kinds))
    if inside is not None:
        statement = statement.where(Node.id.in_(tree.descendants(inside)))
    if category:
        statement = statement.where(func.lower(Node.category) == category.lower())
    nodes = list(session.exec(statement.order_by(Node.updated.desc(), Node.id.desc())).all())
    if sort == "path":
        nodes.sort(key=lambda node: tree.path(node.id).lower())
    return nodes


def _term_filter(term: str, locations: dict[int, str]):
    clauses = []
    for variant in _variants(term):
        in_location = [node_id for node_id, where in locations.items() if variant in where]
        clauses += [
            func.lower(Node.name).contains(variant, autoescape=True),
            func.lower(Node.tags).contains(variant, autoescape=True),
            func.lower(Node.category).contains(variant, autoescape=True),
            func.lower(Node.notes).contains(variant, autoescape=True),
            Node.id.in_(in_location),
        ]
    return or_(*clauses)
