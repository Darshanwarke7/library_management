"""
THE ATHENAEUM ARCHIVE
======================
A menu-driven Library Management System, reborn as a Flask web app.

Mandatory concepts used (mapped for the project report):
- Functions        -> add_book(), search_book(), issue_book(), etc.
- Conditionals      -> validation checks inside every function (if/elif/else)
- Loops             -> for-loops used to scan the `books` list in search/display/issue/return/delete
- Strings           -> string cleaning (.strip(), .lower()), ID generation, formatting
- Lists             -> `books` is a list of dictionaries (the in-memory "database")
- Tuple             -> CATEGORIES is an immutable tuple of allowed book categories
- Dictionary        -> every single book is stored as a dictionary of its details
"""

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# ---------------------------------------------------------------------------
# DATA LAYER
# ---------------------------------------------------------------------------

# TUPLE: fixed set of book categories. A tuple is used because this list of
# categories should never change while the program runs (immutable).
CATEGORIES = (
    "Fiction", "Non-Fiction", "Science", "Technology",
    "History", "Biography", "Fantasy", "Mystery", "Poetry", "Children"
)

# LIST of DICTIONARIES: the "database" of the library.
# Each book is a dictionary -> {id, title, author, category, quantity, issued}
books = [
    {"id": "BK001", "title": "The Silent Orchard", "author": "Rina Kapoor", "category": "Fiction", "quantity": 4, "issued": 1},
    {"id": "BK002", "title": "Machine Minds", "author": "T. Okafor", "category": "Technology", "quantity": 3, "issued": 0},
    {"id": "BK003", "title": "A Brief History of Tides", "author": "S. Whitfield", "category": "Science", "quantity": 2, "issued": 2},
    {"id": "BK004", "title": "The Cartographer's Daughter", "author": "M. Duval", "category": "Fantasy", "quantity": 5, "issued": 1},
    {"id": "BK005", "title": "Empire of Ash", "author": "J. Renwick", "category": "History", "quantity": 3, "issued": 0},
    {"id": "BK006", "title": "Letters to No One", "author": "A. Bhat", "category": "Poetry", "quantity": 2, "issued": 0},
    {"id": "BK007", "title": "The Vanishing Hour", "author": "L. Marsh", "category": "Mystery", "quantity": 3, "issued": 1},
    {"id": "BK008", "title": "Notes from a Quiet Life", "author": "P. Sundaram", "category": "Biography", "quantity": 2, "issued": 0},
]

# Running counter used to generate the next book ID as a STRING like "BK009".
_next_id = len(books) + 1


# ---------------------------------------------------------------------------
# CORE LIBRARY FUNCTIONS  (the "menu options" of the original console app)
# ---------------------------------------------------------------------------

def generate_book_id():
    """STRING formatting: builds an ID such as BK009 from the running counter."""
    global _next_id
    new_id = "BK" + str(_next_id).zfill(3)
    _next_id += 1
    return new_id


def add_book(title, author, category, quantity):
    """Add a new book to the library. Returns (success, message_or_book)."""
    title = title.strip()
    author = author.strip()
    category = category.strip().title()

    # CONDITIONALS: validate every field before touching the list
    if not title or not author:
        return False, "Title and author cannot be empty."
    if category not in CATEGORIES:
        return False, f"Category must be one of: {', '.join(CATEGORIES)}."
    try:
        quantity = int(quantity)
    except (ValueError, TypeError):
        return False, "Quantity must be a whole number."
    if quantity <= 0:
        return False, "Quantity must be at least 1."

    # LOOP: prevent duplicate title+author entries; just bump quantity instead
    for book in books:
        if book["title"].lower() == title.lower() and book["author"].lower() == author.lower():
            book["quantity"] += quantity
            return True, book

    new_book = {
        "id": generate_book_id(),
        "title": title,
        "author": author,
        "category": category,
        "quantity": quantity,
        "issued": 0,
    }
    books.append(new_book)
    return True, new_book


def display_books():
    """Return every book currently on record."""
    return books


def search_book(query):
    """LOOP + STRING matching across id, title, author and category."""
    query = query.strip().lower()
    results = []
    if not query:
        return results
    for book in books:
        if (
            query in book["id"].lower()
            or query in book["title"].lower()
            or query in book["author"].lower()
            or query in book["category"].lower()
        ):
            results.append(book)
    return results


def find_book_by_id(book_id):
    """LOOP: linear scan for a single book by its ID."""
    book_id = book_id.strip().upper()
    for book in books:
        if book["id"] == book_id:
            return book
    return None


def issue_book(book_id, borrower):
    """Issue one copy of a book if a copy is available."""
    book = find_book_by_id(book_id)
    if book is None:
        return False, "No book found with that ID."
    if not borrower or not borrower.strip():
        return False, "Borrower name is required."

    available = book["quantity"] - book["issued"]
    if available <= 0:
        return False, f'"{book["title"]}" has no copies available right now.'

    book["issued"] += 1
    return True, book


def return_book(book_id):
    """Return one copy of a previously issued book."""
    book = find_book_by_id(book_id)
    if book is None:
        return False, "No book found with that ID."
    if book["issued"] <= 0:
        return False, f'"{book["title"]}" has no copies currently on loan.'

    book["issued"] -= 1
    return True, book


def delete_book(book_id):
    """Remove a book entirely from the archive."""
    book = find_book_by_id(book_id)
    if book is None:
        return False, "No book found with that ID."
    books.remove(book)
    return True, book


def get_available_books():
    """Return only books that currently have at least one copy on the shelf."""
    available = []
    for book in books:
        if book["quantity"] - book["issued"] > 0:
            available.append(book)
    return available


def serialize(book):
    """Attach a computed 'available' field for the frontend."""
    b = dict(book)
    b["available"] = book["quantity"] - book["issued"]
    return b


# ---------------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES)


@app.route("/api/categories")
def api_categories():
    return jsonify(list(CATEGORIES))


@app.route("/api/books", methods=["GET"])
def api_get_books():
    return jsonify([serialize(b) for b in display_books()])


@app.route("/api/books/available", methods=["GET"])
def api_available_books():
    return jsonify([serialize(b) for b in get_available_books()])


@app.route("/api/books/search", methods=["GET"])
def api_search_books():
    q = request.args.get("q", "")
    return jsonify([serialize(b) for b in search_book(q)])


@app.route("/api/books", methods=["POST"])
def api_add_book():
    data = request.get_json(force=True) if request.is_json else request.form
    ok, result = add_book(
        data.get("title", ""),
        data.get("author", ""),
        data.get("category", ""),
        data.get("quantity", 0),
    )
    if ok:
        return jsonify({"success": True, "book": serialize(result)}), 201
    return jsonify({"success": False, "message": result}), 400


@app.route("/api/books/<book_id>/issue", methods=["POST"])
def api_issue_book(book_id):
    data = request.get_json(force=True) if request.is_json else request.form
    ok, result = issue_book(book_id, data.get("borrower", ""))
    if ok:
        return jsonify({"success": True, "book": serialize(result)})
    return jsonify({"success": False, "message": result}), 400


@app.route("/api/books/<book_id>/return", methods=["POST"])
def api_return_book(book_id):
    ok, result = return_book(book_id)
    if ok:
        return jsonify({"success": True, "book": serialize(result)})
    return jsonify({"success": False, "message": result}), 400


@app.route("/api/books/<book_id>", methods=["DELETE"])
def api_delete_book(book_id):
    ok, result = delete_book(book_id)
    if ok:
        return jsonify({"success": True, "book": serialize(result)})
    return jsonify({"success": False, "message": result}), 400


if __name__ == "__main__":
    app.run(debug=True)