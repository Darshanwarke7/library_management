// ============================================================
// THE ATHENAEUM — frontend logic
// Talks to the Flask JSON API and renders books as index cards.
// ============================================================

const tabs = document.querySelectorAll(".drawer-tab");
const panels = document.querySelectorAll(".panel");

tabs.forEach(tab => {
  tab.addEventListener("click", () => {
    tabs.forEach(t => t.classList.remove("active"));
    panels.forEach(p => p.classList.remove("active"));
    tab.classList.add("active");
    document.getElementById(tab.dataset.tab).classList.add("active");

    if (tab.dataset.tab === "browse") loadBrowse();
    if (tab.dataset.tab === "available") loadAvailable();
  });
});

function bookCardHTML(book) {
  const outOfStock = book.available <= 0;
  return `
    <article class="index-card ${outOfStock ? "out-of-stock" : ""}">
      <div class="punch-hole"></div>
      <div class="card-id">${book.id}</div>
      <h3 class="card-title">${escapeHTML(book.title)}</h3>
      <p class="card-author">by ${escapeHTML(book.author)}</p>
      <div class="card-meta">
        <span class="card-category">${escapeHTML(book.category)}</span>
        <span class="card-qty">${book.available}/${book.quantity} on shelf</span>
      </div>
      ${book.issued > 0 ? `<div class="stamp stamp-issued">Issued &times;${book.issued}</div>` : ""}
      ${outOfStock ? `<div class="stamp stamp-out">Out</div>` : ""}
    </article>
  `;
}

function escapeHTML(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function renderGrid(el, books, emptyText) {
  if (!books.length) {
    el.innerHTML = `<p class="empty-note">${emptyText}</p>`;
    return;
  }
  el.innerHTML = books.map(bookCardHTML).join("");
}

function showFeedback(el, message, ok) {
  el.textContent = message;
  el.classList.remove("success", "error");
  el.classList.add("show", ok ? "success" : "error");
}

async function loadBrowse() {
  const res = await fetch("/api/books");
  const data = await res.json();
  document.getElementById("browse-count").textContent = `${data.length} title${data.length === 1 ? "" : "s"} on record`;
  renderGrid(document.getElementById("browse-grid"), data, "The catalog is empty. Accession a book to begin.");
}

async function loadAvailable() {
  const res = await fetch("/api/books/available");
  const data = await res.json();
  document.getElementById("available-count").textContent = `${data.length} title${data.length === 1 ? "" : "s"} ready to lend`;
  renderGrid(document.getElementById("available-grid"), data, "Nothing is available right now — every copy is out on loan.");
}

async function loadCategories() {
  const res = await fetch("/api/categories");
  const cats = await res.json();
  const select = document.getElementById("category-select");
  select.innerHTML = cats.map(c => `<option value="${c}">${c}</option>`).join("");
}

document.getElementById("add-form").addEventListener("submit", async e => {
  e.preventDefault();
  const form = e.target;
  const feedback = document.getElementById("add-feedback");
  const payload = {
    title: form.title.value,
    author: form.author.value,
    category: form.category.value,
    quantity: form.quantity.value,
  };
  const res = await fetch("/api/books", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (data.success) {
    showFeedback(feedback, `Accessioned "${data.book.title}" as ${data.book.id}.`, true);
    form.reset();
    form.quantity.value = 1;
  } else {
    showFeedback(feedback, data.message, false);
  }
});

document.getElementById("search-form").addEventListener("submit", async e => {
  e.preventDefault();
  const q = e.target.q.value;
  const res = await fetch(`/api/books/search?q=${encodeURIComponent(q)}`);
  const data = await res.json();
  renderGrid(document.getElementById("search-grid"), data, `No entries match "${q}".`);
});

document.getElementById("issue-form").addEventListener("submit", async e => {
  e.preventDefault();
  const form = e.target;
  const feedback = document.getElementById("issue-feedback");
  const res = await fetch(`/api/books/${encodeURIComponent(form.book_id.value.trim())}/issue`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ borrower: form.borrower.value }),
  });
  const data = await res.json();
  if (data.success) {
    showFeedback(feedback, `"${data.book.title}" issued to ${form.borrower.value}. ${data.book.available} cop${data.book.available === 1 ? "y" : "ies"} left.`, true);
    form.reset();
  } else {
    showFeedback(feedback, data.message, false);
  }
});

document.getElementById("return-form").addEventListener("submit", async e => {
  e.preventDefault();
  const form = e.target;
  const feedback = document.getElementById("return-feedback");
  const res = await fetch(`/api/books/${encodeURIComponent(form.book_id.value.trim())}/return`, {
    method: "POST",
  });
  const data = await res.json();
  if (data.success) {
    showFeedback(feedback, `"${data.book.title}" returned. ${data.book.available} now on the shelf.`, true);
    form.reset();
  } else {
    showFeedback(feedback, data.message, false);
  }
});

document.getElementById("delete-form").addEventListener("submit", async e => {
  e.preventDefault();
  const form = e.target;
  const feedback = document.getElementById("delete-feedback");
  const res = await fetch(`/api/books/${encodeURIComponent(form.book_id.value.trim())}`, {
    method: "DELETE",
  });
  const data = await res.json();
  if (data.success) {
    showFeedback(feedback, `"${data.book.title}" withdrawn from the archive.`, true);
    form.reset();
  } else {
    showFeedback(feedback, data.message, false);
  }
});

loadCategories();
loadBrowse();