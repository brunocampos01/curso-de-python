const search = document.querySelector(".course-search-page");
const form = search.querySelector("form");
const input = form.elements.q;
const status = document.querySelector("#course-search-status");
const lessonSection = document.querySelector("#course-search-lessons");
const contentSection = document.querySelector("#course-search-content");
const locale = document.documentElement.lang;
const formatCount = new Intl.NumberFormat(locale);
const labels = search.dataset;
const pageSize = 12;

function fold(text) {
  return text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
}

function score(text, query, terms) {
  if (!terms.every(term => text.includes(term))) return 0;
  if (text === query) return 4;
  if (text.startsWith(query)) return 3;
  if (text.includes(query)) return 2;
  return 1;
}

function highlight(element, text, terms) {
  const normalized = fold(text);
  let cursor = 0;
  while (cursor < text.length) {
    let start = text.length;
    let end = start;
    for (const term of terms) {
      const position = normalized.indexOf(term, cursor);
      if (position >= 0 && (position < start || position === start && position + term.length > end)) {
        start = position;
        end = start + term.length;
      }
    }
    element.append(text.slice(cursor, start));
    if (start === text.length) break;
    const mark = document.createElement("mark");
    mark.textContent = text.slice(start, end);
    element.append(mark);
    cursor = end;
  }
}

function excerpt(fragment, query, terms) {
  const phrase = fragment.normalized.indexOf(query);
  const match = phrase >= 0 ? phrase : fragment.normalized.indexOf(terms[0]);
  const start = Math.max(0, match - 58);
  const end = Math.min(fragment.text.length, start + Math.max(180, query.length + 70));
  return (start ? "…" : "") + fragment.text.slice(start, end).trim() +
    (end < fragment.text.length ? "…" : "");
}

function resultItem(lesson, fragment, query, terms) {
  const item = document.createElement("li");
  const context = document.createElement("p");
  context.className = "course-search-context";
  context.textContent = lesson.topics.join(" › ");
  if (fragment?.section) {
    const sectionName = document.createElement("span");
    sectionName.lang = lesson.language;
    sectionName.textContent = fragment.section;
    context.append(" › ", sectionName);
  }
  if (lesson.language !== locale) context.append(" · ", labels.fallback);

  const link = document.createElement("a");
  const url = new URL("../" + lesson.route, document.baseURI);
  if (fragment?.anchor) url.hash = encodeURIComponent(fragment.anchor);
  link.href = url.href;
  link.lang = lesson.language;
  highlight(link, lesson.title, terms);
  item.append(context, link);
  if (fragment) {
    const preview = document.createElement("p");
    preview.lang = lesson.language;
    highlight(preview, excerpt(fragment, query, terms), terms);
    item.append(preview);
  }
  return item;
}

function show(section, matches, query, terms) {
  section.hidden = matches.length === 0;
  const list = section.querySelector("ul");
  list.replaceChildren();
  section.querySelector("button")?.remove();
  if (section.hidden) return;

  function append(start) {
    for (const {lesson, fragment} of matches.slice(start, start + pageSize)) {
      list.append(resultItem(lesson, fragment, query, terms));
    }
  }

  append(0);
  if (matches.length <= pageSize) return;
  const more = document.createElement("button");
  more.type = "button";
  more.className = "btn btn-outline-primary";
  more.textContent = labels.more;
  more.addEventListener("click", () => {
    const start = list.children.length;
    append(start);
    list.children[start].querySelector("a").focus();
    if (list.children.length === matches.length) more.remove();
  });
  section.append(more);
}

function saveQuery() {
  const url = new URL(location.href);
  const query = input.value.trim();
  if (query) url.searchParams.set("q", query);
  else url.searchParams.delete("q");
  if (form.elements.scope.value !== "all") url.searchParams.set("scope", form.elements.scope.value);
  else url.searchParams.delete("scope");
  history.replaceState(null, "", url);
  for (const item of document.querySelectorAll("#quarto-header .dropdown-item[hreflang]")) {
    const alternate = new URL(item.href);
    alternate.search = url.search;
    item.href = alternate.href;
  }
}

let index;
let failed = false;
let pending;

function update() {
  saveQuery();
  const query = fold(input.value.trim().replace(/\s+/g, " "));
  const terms = [...new Set(query.split(" ").filter(Boolean))];
  const scope = form.elements.scope.value;
  const lessons = [];
  const content = [];
  if (index && terms.length) {
    for (const lesson of index) {
      if (scope !== "content") {
        const rank = score(lesson.normalized, query, terms);
        if (rank) lessons.push({lesson, rank});
      }
      if (scope !== "lessons") {
        let best;
        let rank = 0;
        for (const fragment of lesson.fragments) {
          const match = score(fragment.normalized, query, terms);
          if (match > rank) {
            best = fragment;
            rank = match;
          }
        }
        if (best) content.push({lesson, fragment: best, rank});
      }
    }
  }
  const order = (a, b) => b.rank - a.rank;
  show(lessonSection, lessons.sort(order), query, terms);
  show(contentSection, content.sort(order), query, terms);

  const total = lessons.length + content.length;
  if (failed) status.textContent = labels.error;
  else if (!terms.length) status.textContent = labels.begin;
  else if (!index) status.textContent = labels.loading;
  else if (!total) status.textContent = labels.empty;
  else status.textContent = total === 1 ? labels.one : labels.total.replace("{count}", formatCount.format(total));
}

function scheduleUpdate() {
  clearTimeout(pending);
  pending = setTimeout(update, 120);
}

const initial = new URLSearchParams(location.search);
input.value = (initial.get("q") ?? "").slice(0, input.maxLength);
const scope = initial.get("scope");
if (scope === "lessons" || scope === "content") form.elements.scope.value = scope;

input.addEventListener("input", event => {
  if (!event.isComposing) scheduleUpdate();
});
input.addEventListener("compositionend", scheduleUpdate);
form.addEventListener("change", update);
form.addEventListener("submit", event => {
  event.preventDefault();
  update();
});
update();

fetch("../course-search-index.json")
  .then(response => {
    if (!response.ok) throw new Error("Search index unavailable");
    return response.json();
  })
  .then(data => {
    for (const lesson of data) {
      lesson.title = lesson.title.normalize("NFC");
      lesson.normalized = fold(lesson.title);
      for (const fragment of lesson.fragments) {
        fragment.text = fragment.text.normalize("NFC");
        fragment.normalized = fold(fragment.text);
      }
    }
    index = data;
  })
  .catch(() => { failed = true; })
  .finally(update);
