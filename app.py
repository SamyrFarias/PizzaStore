from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "pizza-secret"

PIZZAS = [
    {"id": 1, "name": "Calabresa",          "price": 35, "category": "classica"},
    {"id": 2, "name": "Frango com Catupiry","price": 40, "category": "especial"},
    {"id": 3, "name": "Portuguesa",         "price": 42, "category": "classica"},
    {"id": 4, "name": "Marguerita",         "price": 38, "category": "veggie"},
]


# ── helpers ──────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ── AUTH ─────────────────────────────────────────────────

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form["email"]
        password = request.form["password"]
        conn = get_db()
        user = conn.execute(
            "SELECT id, name FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        conn.close()
        if user:
            session["user_id"]   = user["id"]
            session["user_name"] = user["name"]
            return redirect("/menu")
        return render_template("login.html", error="E-mail ou senha incorretos.")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (request.form["name"], request.form["email"], request.form["password"])
            )
            conn.commit()
            conn.close()
            return redirect("/")
        except sqlite3.IntegrityError:
            conn.close()
            return render_template("register.html", error="Este e-mail já está cadastrado.")
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ── MENU ─────────────────────────────────────────────────

@app.route("/menu")
def menu():
    if "user_id" not in session:
        return redirect("/")

    pizzas   = list(PIZZAS)
    search   = request.args.get("search", "").strip().lower()
    category = request.args.get("category", "")
    sort     = request.args.get("sort", "")

    if search:
        pizzas = [p for p in pizzas if search in p["name"].lower()]
    if category:
        pizzas = [p for p in pizzas if p["category"] == category]
    if sort == "price_asc":
        pizzas = sorted(pizzas, key=lambda p: p["price"])
    elif sort == "price_desc":
        pizzas = sorted(pizzas, key=lambda p: p["price"], reverse=True)

    return render_template(
        "menu.html",
        pizzas=pizzas,
        user_name=session["user_name"],
        search=search,
        category=category,
        sort=sort,
    )


# ── CART ─────────────────────────────────────────────────

@app.route("/add-to-cart/<int:pizza_id>")
def add_to_cart(pizza_id):
    if "user_id" not in session:
        return redirect("/")
    cart = session.get("cart", [])
    cart.append(pizza_id)
    session["cart"] = cart
    return redirect("/menu")


@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect("/")
    cart_ids = session.get("cart", [])
    items, total = [], 0
    for pizza in PIZZAS:
        qty = cart_ids.count(pizza["id"])
        if qty:
            subtotal = qty * pizza["price"]
            total   += subtotal
            items.append({
                "pizza_id": pizza["id"],
                "name":     pizza["name"],
                "quantity": qty,
                "subtotal": subtotal,
            })
    return render_template("cart.html", items=items, total=total)


@app.route("/remove-from-cart/<int:pizza_id>")
def remove_from_cart(pizza_id):
    if "user_id" not in session:
        return redirect("/")
    cart = session.get("cart", [])
    if pizza_id in cart:
        cart.remove(pizza_id)
    session["cart"] = cart
    return redirect("/cart")


# ── CHECKOUT / PAYMENT ───────────────────────────────────

@app.route("/checkout")
def checkout():
    if "user_id" not in session:
        return redirect("/")
    cart_ids = session.get("cart", [])
    if not cart_ids:
        return redirect("/cart")
    total = sum(
        p["price"] * cart_ids.count(p["id"])
        for p in PIZZAS if cart_ids.count(p["id"])
    )
    return render_template("checkout.html", total=total)


@app.route("/confirm-order", methods=["POST"])
def confirm_order():
    if "user_id" not in session:
        return redirect("/")

    cart_ids = session.get("cart", [])
    if not cart_ids:
        return redirect("/cart")

    # build order summary
    item_names = []
    total = 0
    for pizza in PIZZAS:
        qty = cart_ids.count(pizza["id"])
        if qty:
            item_names.append(pizza["name"])
            total += qty * pizza["price"]

    items_str = ", ".join(item_names)
    date_str  = datetime.now().strftime("%d/%m/%Y %H:%M")

    conn = get_db()
    conn.execute(
        "INSERT INTO orders(user_id, items, total, date) VALUES(?,?,?,?)",
        (session["user_id"], items_str, total, date_str)
    )
    conn.commit()
    conn.close()

    session["cart"] = []          # esvazia carrinho
    session["last_order_items"] = items_str
    session["last_order_total"]  = total

    return render_template("order_confirmed.html",
                           items=items_str, total=total)


# ── HISTORY ──────────────────────────────────────────────

@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect("/")
    conn = get_db()
    rows = conn.execute(
        "SELECT id, items, total, date FROM orders WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()
    conn.close()
    orders = [{"id": r["id"], "pizzas": r["items"], "total": r["total"], "date": r["date"]} for r in rows]
    return render_template("history.html", orders=orders)


@app.route("/history/clear")
def clear_history():
    if "user_id" not in session:
        return redirect("/")
    conn = get_db()
    conn.execute("DELETE FROM orders WHERE user_id=?", (session["user_id"],))
    conn.commit()
    conn.close()
    return redirect("/history")


if __name__ == "__main__":
    app.run(debug=True)
