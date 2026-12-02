# 0002. One tree for places, boxes and items

- **Status:** Accepted, 30 November 2026
- **Affects:** [DATA_MODEL.md](../DATA_MODEL.md), [API.md](../API.md)

## Context

The first design had two tables: `Place` (rooms, cupboards, shelves) and `Item` (belongings), with history recorded for items only.

That breaks down at boxes, trunks and bags. A box is a place, because things are kept in it. It is also a belonging, because it has a photo, a description of its contents, and gets carried from the attic to the bedroom. With two tables, a box has to be a `Place`, and then places need photos, notes, search, moves and history, which is everything an item has.

Boxes are not a corner case for Homie. Research on abandoned inventory apps points to tracking the container instead of every object as the way to keep upkeep bearable, and that became a product principle in the [PRD](../PRD.md).

## Decision

Store rooms, shelves, boxes and belongings in one table, `node`, each with a pointer to the node it is inside and a `kind` of `place`, `container` or `item`. History is recorded for every node.

## Evidence

- Homebox, the most used open-source home inventory, started with separate items and locations and merged them into one "entity" structure in v0.26.0 (2026). The merge removed its `/items` and `/locations` API endpoints and broke third-party clients ([release notes](https://github.com/sysadminsmedia/homebox/releases/tag/v0.26.0), [upgrade guide](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/entity-merge-upgrade.mdx)).
- Grocy's flat list of locations has had an open request for sub-locations since 2019 ([issue](https://github.com/grocy/grocy/issues/481)).
- InvenTree nests locations to any depth and lets a location hold sub-locations, stock, or both ([docs](https://docs.inventree.org/en/stable/stock/)).

## Consequences

**Good**

- Moving a box moves everything inside it, by changing one row.
- A box can be photographed, described, searched for and labelled like anything else.
- One set of endpoints, one search, one history.
- Making this choice before anyone has data costs nothing. Homebox paid for it with a breaking release.

**Costs**

- "Node" is a programmer's word. The interface never shows it; people see Places, Boxes and Things.
- Columns such as `qty` and `expiry` exist on rooms, where they mean nothing.
- Some rules can no longer be expressed by table structure and are checked in code instead: only places and containers hold things, and a node cannot be moved inside itself.

## Alternatives considered

- **Two tables, add box features to `Place` later.** Rejected: it ends with two near-identical tables and the same migration Homebox had to do.
- **A fixed hierarchy** (location, area, bin, item), as OpenBin uses. Rejected: homes are not that regular, and users of other projects ask for arbitrary depth.
