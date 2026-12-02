"use strict";

// Every sentence the app shows lives here, so a Hindi version can be added later.
const TEXT = {
  kind: { item: "Thing", container: "Box", place: "Place" },
  icon: { item: "🏷️", container: "📦", place: "📍" },
  addTitle: { item: "Add a thing", container: "Add a box or bag", place: "Add a place" },
  notesHint: {
    item: "Anything worth remembering",
    container: "What is inside? For example: winter clothes, blankets",
    place: "What is kept here?",
  },
  notKept: "Not kept anywhere yet",
  nowhere: "Not kept anywhere",
  topLevel: "Not inside anything",
  seen: (when) => `Last seen ${when}`,
  justNow: "just now",
  recentSummary: (n) => (n === 1 ? "1 thing, newest first" : `${n} things, newest first`),
  placesSummary: (n) => (n === 1 ? "1 place or box" : `${n} places and boxes`),
  searchSummary: (n, q) =>
    n === 0 ? `Nothing matches “${q}”. Try fewer or shorter words.` : `${n} ${n === 1 ? "match" : "matches"} for “${q}”`,
  inside: "Inside",
  nothingInside: "Nothing inside yet.",
  addHere: "Add something here",
  moveTo: "Move to",
  move: "Move",
  history: "Where it has been",
  event: { created: "Added", moved: "Moved" },
  removedPlace: "a place that was later deleted",
  delete: "Delete",
  confirmDelete: (name) => `Delete “${name}”? This cannot be undone.`,
  saved: (name) => `Saved “${name}”.`,
  moved: (where) => (where ? `Moved to ${where}.` : "Moved. It is not kept anywhere now."),
  deleted: "Deleted.",
  saving: "Saving…",
  takePhoto: "📷 Take a photo",
  changePhoto: "Change photo",
  quantity: (n) => `Quantity: ${n}`,
  expired: (d) => `Expired ${d}`,
  expires: (d) => `Expires ${d}`,
  offline: "Cannot reach Homie. Is this phone on the home Wi-Fi?",
  failed: (status) => `Something went wrong (error ${status}).`,
};

const MAX_PHOTO_SIDE = 1600; // pixels; keeps uploads small and fast

const state = {
  view: "recent",
  holders: [], // places and boxes, sorted by path
  lastParent: localStorage.getItem("homie.lastParent") || "",
  placeTarget: null, // the <select> to fill after creating a new place
};

const $ = (selector) => document.querySelector(selector);

/* ---------- Small helpers ---------- */

// Build elements without ever parsing HTML: names and notes are user input.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (key === "class") node.className = value;
    else if (key === "style") node.style.cssText = value;
    else node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

async function api(path, { method = "GET", json, form } = {}) {
  const options = { method, headers: {} };
  if (form) options.body = form;
  if (json !== undefined) {
    options.body = JSON.stringify(json);
    options.headers["Content-Type"] = "application/json";
  }
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error(TEXT.offline);
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(describeError(data, response.status));
  return data;
}

function describeError(data, status) {
  const detail = data && data.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length) return detail.map((d) => d.msg).join(" ");
  return TEXT.failed(status);
}

let toastTimer;
function toast(message) {
  const box = $("#toast");
  // An open sheet sits above the page, so show the message inside the top one.
  const openSheets = [...document.querySelectorAll("dialog[open]")];
  (openSheets.at(-1) || document.body).append(box);
  box.textContent = message;
  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (box.hidden = true), 4000);
}

// Run an async action and show any error to the person instead of failing silently.
async function attempt(action) {
  try {
    return await action();
  } catch (error) {
    toast(error.message);
    return undefined;
  }
}

const relative = new Intl.RelativeTimeFormat("en", { numeric: "auto" });
const STEPS = [
  ["year", 31536000],
  ["month", 2592000],
  ["week", 604800],
  ["day", 86400],
  ["hour", 3600],
  ["minute", 60],
];

function ago(iso) {
  const seconds = Math.round((Date.parse(iso) - Date.now()) / 1000);
  for (const [unit, size] of STEPS) {
    if (Math.abs(seconds) >= size) return relative.format(Math.round(seconds / size), unit);
  }
  return TEXT.justNow;
}

function longDate(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

function expiryText(isoDate) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const day = new Date(`${isoDate}T00:00:00`);
  const days = Math.round((day - today) / 86400000);
  const when = days === 0 ? "today" : relative.format(days, "day");
  return { text: days < 0 ? TEXT.expired(when) : TEXT.expires(when), soon: days <= 7 };
}

/* ---------- Places and boxes, for the "where" pickers ---------- */

async function loadHolders() {
  state.holders = await api("/api/nodes?kind=place&kind=container&sort=path");
}

function fillHolders(select, { selected = "", exclude = new Set(), emptyLabel = TEXT.nowhere } = {}) {
  const options = state.holders
    .filter((holder) => !exclude.has(holder.id))
    .map((holder) => el("option", { value: String(holder.id) }, holder.path));
  select.replaceChildren(el("option", { value: "" }, emptyLabel), ...options);
  select.value = String(selected ?? "");
  if (select.value !== String(selected ?? "")) select.value = "";
}

/* ---------- The list ---------- */

function depthOf(node, byId) {
  let depth = 0;
  let parent = byId.get(node.parent_id);
  while (parent && depth < 20) {
    depth += 1;
    parent = byId.get(parent.parent_id);
  }
  return depth;
}

function renderRow(node, depth = 0) {
  const thumb = node.photo_url
    ? el("img", { class: "thumb", src: node.photo_url, alt: "", loading: "lazy" })
    : el("span", { class: "thumb icon", "aria-hidden": "true" }, TEXT.icon[node.kind]);
  const where = node.location || (node.kind === "item" ? TEXT.notKept : "");
  return el(
    "li",
    {},
    el(
      "button",
      { type: "button", class: "row", style: `--depth: ${depth}`, onclick: () => attempt(() => openDetail(node.id)) },
      thumb,
      el(
        "span",
        { class: "row-text" },
        el("span", { class: "row-name" }, node.name),
        where && el("span", { class: "row-where" }, where),
        el("span", { class: "row-when" }, `${TEXT.kind[node.kind]} · ${TEXT.seen(ago(node.last_seen))}`),
      ),
    ),
  );
}

async function refresh() {
  const query = $("#q").value.trim();
  await loadHolders();
  let nodes;
  let summary;
  let rows;
  if (query) {
    nodes = await api(`/api/nodes?q=${encodeURIComponent(query)}`);
    summary = TEXT.searchSummary(nodes.length, query);
    rows = nodes.map((node) => renderRow(node));
  } else if (state.view === "places") {
    nodes = state.holders;
    const byId = new Map(nodes.map((node) => [node.id, node]));
    summary = TEXT.placesSummary(nodes.length);
    rows = nodes.map((node) => renderRow(node, depthOf(node, byId)));
  } else {
    nodes = await api("/api/nodes?kind=item&kind=container");
    summary = TEXT.recentSummary(nodes.length);
    rows = nodes.map((node) => renderRow(node));
  }
  const empty = !query && nodes.length === 0 && state.holders.length === 0;
  $("#welcome").hidden = !empty;
  $("#summary").textContent = empty || (!query && nodes.length === 0) ? "" : summary;
  $("#results").replaceChildren(...rows);
}

function setView(view) {
  state.view = view;
  for (const tab of document.querySelectorAll(".tab")) {
    tab.setAttribute("aria-pressed", String(tab.dataset.view === view));
  }
  attempt(refresh);
}

/* ---------- Adding ---------- */

let previewUrl;

function setAddKind(kind) {
  const form = $("#add-form");
  form.elements.kind.value = kind;
  $("#add-title").textContent = TEXT.addTitle[kind];
  form.elements.notes.placeholder = TEXT.notesHint[kind];
}

function resetPhoto() {
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = undefined;
  $("#add-preview").hidden = true;
  $("#add-preview").removeAttribute("src");
  $("#add-photo-label").textContent = TEXT.takePhoto;
}

function openAdd({ kind = "item", parentId } = {}) {
  const form = $("#add-form");
  form.reset();
  resetPhoto();
  setAddKind(kind);
  fillHolders($("#add-parent"), { selected: parentId ?? state.lastParent });
  $("#add-dialog").showModal();
}

// Shrink a phone photo to a JPEG before upload. Falls back to the original file.
async function shrinkPhoto(file) {
  if (!("createImageBitmap" in window)) return file;
  try {
    const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
    const scale = Math.min(1, MAX_PHOTO_SIDE / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bitmap.width * scale);
    canvas.height = Math.round(bitmap.height * scale);
    canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    if (bitmap.close) bitmap.close();
    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
    return blob ? new File([blob], "photo.jpg", { type: "image/jpeg" }) : file;
  } catch {
    return file;
  }
}

async function submitAdd(event) {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;
  const save = form.querySelector('[type="submit"]');
  save.disabled = true;
  save.textContent = TEXT.saving;
  try {
    const data = new FormData(form);
    const file = $("#add-photo").files[0];
    data.delete("photo");
    if (file) {
      const photo = await shrinkPhoto(file);
      data.append("photo", photo, photo.name || "photo.jpg");
    }
    const node = await api("/api/nodes", { method: "POST", form: data });
    state.lastParent = data.get("parent_id") || "";
    localStorage.setItem("homie.lastParent", state.lastParent);
    $("#add-dialog").close();
    toast(TEXT.saved(node.name));
    await refresh();
  } catch (error) {
    toast(error.message);
  } finally {
    save.disabled = false;
    save.textContent = "Save";
  }
}

/* ---------- New place ---------- */

function openNewPlace(target) {
  state.placeTarget = target || null;
  const form = $("#place-form");
  form.reset();
  const current = target ? target.value : "";
  fillHolders($("#place-parent"), { selected: current, emptyLabel: TEXT.topLevel });
  $("#place-dialog").showModal();
}

async function submitPlace(event) {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;
  await attempt(async () => {
    const place = await api("/api/nodes", { method: "POST", form: new FormData(form) });
    $("#place-dialog").close();
    toast(TEXT.saved(place.name));
    await refresh();
    if (state.placeTarget) fillHolders(state.placeTarget, { selected: place.id });
  });
}

/* ---------- One thing, box or place ---------- */

async function openDetail(id) {
  const node = await api(`/api/nodes/${id}`);
  const isHolder = node.kind !== "item";
  const insideAll = isHolder ? await api(`/api/nodes?inside=${id}`) : [];
  const children = insideAll.filter((child) => child.parent_id === node.id);
  const blocked = new Set([node.id, ...insideAll.map((child) => child.id)]);

  $("#detail-title").textContent = node.name;
  const facts = [el("li", { class: "chip" }, TEXT.kind[node.kind])];
  if (node.category) facts.push(el("li", { class: "chip" }, node.category));
  if (node.qty !== 1) facts.push(el("li", { class: "chip" }, TEXT.quantity(node.qty)));
  if (node.expiry) {
    const expiry = expiryText(node.expiry);
    facts.push(el("li", { class: expiry.soon ? "chip warn" : "chip" }, expiry.text));
  }
  for (const tag of node.tags) facts.push(el("li", { class: "chip" }, `#${tag}`));

  const select = el("select", { id: "move-target", "aria-label": TEXT.moveTo });
  fillHolders(select, { selected: node.parent_id ?? "", exclude: blocked });

  const body = [
    node.photo_url && el("img", { class: "detail-photo", src: node.photo_url, alt: `Photo of ${node.name}` }),
    el(
      "div",
      {},
      el("p", { class: "where" }, node.location || TEXT.notKept),
      el("p", { class: "seen" }, TEXT.seen(ago(node.last_seen))),
    ),
    el("ul", { class: "chips" }, facts),
    node.notes && el("p", { class: "notes" }, node.notes),
  ];

  if (isHolder) {
    body.push(
      el("h3", { class: "section-title" }, TEXT.inside),
      children.length
        ? el("ul", { class: "results" }, children.map((child) => renderRow(child)))
        : el("p", { class: "muted" }, TEXT.nothingInside),
      el(
        "button",
        {
          type: "button",
          class: "button",
          onclick: () => {
            $("#detail-dialog").close();
            openAdd({ parentId: node.id });
          },
        },
        TEXT.addHere,
      ),
    );
  }

  body.push(
    el("h3", { class: "section-title" }, TEXT.moveTo),
    el(
      "div",
      { class: "inline" },
      select,
      el("button", { type: "button", class: "button primary", onclick: () => attempt(() => moveNode(node, select.value)) }, TEXT.move),
    ),
    el("h3", { class: "section-title" }, TEXT.history),
    el(
      "ul",
      { class: "history" },
      node.history.map((entry) =>
        el(
          "li",
          {},
          `${TEXT.event[entry.event] || entry.event}: ${entry.location || TEXT.nowhere}`,
          el("small", {}, `${ago(entry.timestamp)} · ${longDate(entry.timestamp)}`),
        ),
      ),
    ),
    el("div", { class: "actions" }, el("button", { type: "button", class: "button danger", onclick: () => attempt(() => deleteNode(node)) }, TEXT.delete)),
  );

  $("#detail-body").replaceChildren(...body.filter(Boolean));
  const dialog = $("#detail-dialog");
  if (!dialog.open) dialog.showModal();
}

async function moveNode(node, parentValue) {
  const parentId = parentValue ? Number(parentValue) : null;
  const moved = await api(`/api/nodes/${node.id}`, { method: "PATCH", json: { parent_id: parentId } });
  toast(TEXT.moved(moved.location));
  await refresh();
  await openDetail(node.id);
}

async function deleteNode(node) {
  if (!confirm(TEXT.confirmDelete(node.name))) return;
  await api(`/api/nodes/${node.id}`, { method: "DELETE" });
  $("#detail-dialog").close();
  toast(TEXT.deleted);
  await refresh();
}

/* ---------- Wiring ---------- */

function debounce(fn, wait) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

function start() {
  const search = $("#q");
  search.addEventListener("input", debounce(() => attempt(refresh), 200));
  $("#search-form").addEventListener("submit", (event) => {
    event.preventDefault();
    search.blur();
    attempt(refresh);
  });

  for (const tab of document.querySelectorAll(".tab")) {
    tab.addEventListener("click", () => setView(tab.dataset.view));
  }

  $("#add-button").addEventListener("click", () => openAdd());
  $("#add-form").addEventListener("submit", submitAdd);
  $("#place-form").addEventListener("submit", submitPlace);

  $("#add-form").addEventListener("change", (event) => {
    if (event.target.name === "kind") setAddKind(event.target.value);
  });

  $("#add-photo").addEventListener("change", (event) => {
    const file = event.target.files[0];
    resetPhoto();
    if (!file) return;
    previewUrl = URL.createObjectURL(file);
    $("#add-preview").src = previewUrl;
    $("#add-preview").hidden = false;
    $("#add-photo-label").textContent = TEXT.changePhoto;
  });

  document.addEventListener("click", (event) => {
    const closer = event.target.closest("[data-close]");
    if (closer) closer.closest("dialog").close();
    const newPlace = event.target.closest('[data-action="new-place"]');
    if (newPlace) {
      const inAddForm = newPlace.closest("#add-dialog");
      openNewPlace(inAddForm ? $("#add-parent") : null);
    }
  });

  // Offline use and installing need HTTPS. Over plain HTTP on the home network, skip quietly.
  if ("serviceWorker" in navigator && window.isSecureContext) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }

  attempt(refresh);
}

start();
