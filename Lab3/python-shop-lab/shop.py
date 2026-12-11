"""E-commerce training application: Flask UI and JSON API."""
import os
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path

import bcrypt
import jwt
from flask import (
    Flask, flash, g, jsonify, redirect, render_template, request, session, url_for,
)
from jinja2 import DictLoader

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
    password_hash BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL CHECK(price >= 0),
    stock INTEGER NOT NULL CHECK(stock >= 0)
);
CREATE TABLE IF NOT EXISTS cart (
    user_id INTEGER NOT NULL REFERENCES users(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL CHECK(quantity > 0), PRIMARY KEY(user_id, product_id)
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    address TEXT NOT NULL, total INTEGER NOT NULL,
    payment_status TEXT NOT NULL DEFAULT 'Pending',
    order_status TEXT NOT NULL DEFAULT 'Pending'
);
CREATE TABLE IF NOT EXISTS order_items (
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    name TEXT NOT NULL, quantity INTEGER NOT NULL, price INTEGER NOT NULL,
    PRIMARY KEY(order_id, product_id)
);
"""
DEMO = [(1, "Клавиатура", 349000, 100), (2, "Мышь", 159000, 100),
        (3, "Монитор", 1899000, 0)]

TEMPLATES = {
    "base.html": """
<!doctype html>
<html lang="ru">
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Python Shop</title>
<style>
body {font: 16px system-ui,sans-serif; max-width: 840px; margin: 2rem auto; padding: 0 1rem}
nav {display:flex; align-items:center; gap:1rem; flex-wrap:wrap}
article {padding:1rem; margin:1rem 0; border:1px solid #ccd4df}
label {display:block; margin:.8rem 0}
input,button {font:inherit; padding:.4rem}
</style>
<nav aria-label="Основное">
<a href="{{ url_for('catalog') }}">Каталог</a>
{% if g.user %}
  <a href="{{ url_for('basket') }}">Корзина</a>
  <span data-testid="current-user">{{ g.user.name }}</span>
  <form method="post" action="{{ url_for('logout') }}">
    <input type="hidden" name="csrf" value="{{ csrf_token() }}"><button>Выйти</button>
  </form>
{% else %}
  <a href="{{ url_for('signup') }}">Регистрация</a><a href="{{ url_for('signin') }}">Вход</a>
{% endif %}
</nav>
<main>
{% for message in get_flashed_messages() %}<p role="status">{{ message }}</p>{% endfor %}
{% block content %}{% endblock %}
</main>
</html>
""",
    "catalog.html": """
{% extends 'base.html' %}{% block content %}<h1>Каталог</h1>
<form method="get"><label>Поиск товара <input name="q" value="{{ q }}"></label>
<button>Найти</button></form>
{% for item in products %}
<article><h2>{{ item.name }}</h2><p>{{ item.price | money }}</p>
{% if item.stock < 1 %}<p>Нет в наличии</p>
{% elif g.user %}
<form method="post" action="{{ url_for('basket_add', product_id=item.id) }}">
<input type="hidden" name="csrf" value="{{ csrf_token() }}"><button>В корзину</button></form>
{% endif %}</article>
{% else %}<p>Ничего не найдено</p>{% endfor %}
{% endblock %}
""",
    "auth.html": """
{% extends 'base.html' %}{% block content %}<h1>{{ title }}</h1>
<form method="post">
<input type="hidden" name="csrf" value="{{ csrf_token() }}">
{% if register %}<label>Имя <input name="name" autocomplete="name" required></label>{% endif %}
<label>Email <input name="email" type="email" autocomplete="email" required></label>
<label>Пароль <input name="password" type="password"
 autocomplete="{{ 'new-password' if register else 'current-password' }}" required></label>
<button>{{ 'Зарегистрироваться' if register else 'Войти' }}</button>
</form>{% endblock %}
""",
    "basket.html": """
{% extends 'base.html' %}{% block content %}<h1>Корзина</h1>
{% for item in items %}
<article><h2>{{ item.name }}</h2><p>Количество: {{ item.quantity }}</p>
<form method="post" action="{{ url_for('basket_remove', product_id=item.product_id) }}">
<input type="hidden" name="csrf" value="{{ csrf_token() }}"><button>Удалить</button></form></article>
{% else %}<p>Корзина пуста</p>{% endfor %}
{% if items %}<p>Итого: {{ total | money }}</p>
<a href="{{ url_for('checkout') }}">Оформить заказ</a>{% endif %}
{% endblock %}
""",
    "checkout.html": """
{% extends 'base.html' %}{% block content %}<h1>Оформление заказа</h1>
<form method="post"><input type="hidden" name="csrf" value="{{ csrf_token() }}">
<label>Адрес доставки <input name="address" maxlength="250" required></label>
<button>Подтвердить заказ</button></form>{% endblock %}
""",
    "placed.html": """
{% extends 'base.html' %}{% block content %}<h1>Заказ оформлен</h1>
<p data-testid="order-number">Заказ №{{ order.id }}</p><p>Итого: {{ order.total | money }}</p>
{% endblock %}
""",
    "error.html": """
{% extends 'base.html' %}{% block content %}<h1>Ошибка</h1><p role="alert">{{ message }}</p>
{% endblock %}
""",
}


class StoreError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def clean_text(value, minimum, maximum, label):
    text = value.strip() if isinstance(value, str) else ""
    if not minimum <= len(text) <= maximum:
        raise StoreError(f"Проверьте поле «{label}»")
    return text


def normalize_email(value):
    import re

    email = clean_text(value, 3, 254, "Email").lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise StoreError("Некорректный email")
    return email


def password_bytes(value):
    if not isinstance(value, str) or len(value) < 8:
        raise StoreError("Пароль должен содержать не менее 8 символов")
    raw = value.encode("utf-8")
    if len(raw) > 72:
        raise StoreError("Пароль не должен превышать 72 байта UTF-8")
    return raw


def positive_int(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 2**63 - 1:
        raise StoreError("Ожидается положительное целое число")
    return value


def money(cents):
    rubles, kopecks = divmod(cents, 100)
    return f"{rubles}.{kopecks:02d} ₽"


def cart_total(items):
    return sum(item["price"] * item["quantity"] for item in items)


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SHOP_SECRET"),
        DATABASE=os.getenv("SHOP_DB", str(Path(app.instance_path) / "shop.sqlite3")),
        SEED_DEMO=os.getenv("SHOP_SEED_DEMO") == "1",
        BCRYPT_ROUNDS=12,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("SHOP_HTTPS") == "1",
    )
    app.config.update(config or {})
    if not app.secret_key or len(app.secret_key) < 32:
        raise RuntimeError("Задайте SHOP_SECRET длиной не менее 32 символов")
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)

    def connect():
        conn = sqlite3.connect(app.config["DATABASE"], timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    with closing(connect()) as conn, conn:
        conn.executescript(SCHEMA)
        if app.config["SEED_DEMO"]:
            conn.executemany("INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?)", DEMO)

    def db():
        if "db" not in g:
            g.db = connect()
        return g.db

    @app.teardown_appcontext
    def close_db(_error):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    app.jinja_loader = DictLoader(TEMPLATES)
    app.add_template_filter(money)
    # Unknown-account login still performs bcrypt work.
    dummy_hash = bcrypt.hashpw(
        secrets.token_bytes(32), bcrypt.gensalt(app.config["BCRYPT_ROUNDS"])
    )

    def is_api():
        return request.path.startswith("/api/")

    def new_token(user_id, source):
        now = datetime.now(timezone.utc)
        return jwt.encode(
            {"sub": str(user_id), "iat": now, "exp": now + timedelta(hours=2),
             "iss": "python-shop", "aud": source},
            app.secret_key, algorithm="HS256",
        )

    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        return session["csrf"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def authenticate():
        api = is_api()
        if not api and request.method == "POST":
            expected = session.get("csrf", "")
            received = request.form.get("csrf", "")
            if not expected or not secrets.compare_digest(expected.encode(), received.encode()):
                raise StoreError("Недействительный CSRF-токен", 400)
        token = (
            request.headers.get("Authorization", "").removeprefix("Bearer ")
            if api and request.headers.get("Authorization", "").startswith("Bearer ")
            else (None if api else session.get("token"))
        )
        g.user = None
        if token:
            try:
                claims = jwt.decode(
                    token, app.secret_key, algorithms=["HS256"], issuer="python-shop",
                    audience="api" if api else "web", options={"require": ["exp", "sub", "iat"]},
                )
                user_id = int(claims["sub"])
            except (jwt.InvalidTokenError, ValueError, TypeError):
                return
            g.user = db().execute(
                "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
            ).fetchone()

    def require_user(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if g.user is None:
                if is_api():
                    raise StoreError("Требуется вход", 401)
                return redirect(url_for("signin"))
            return view(*args, **kwargs)
        return wrapper

    @app.errorhandler(StoreError)
    def handle_store_error(error):
        if is_api():
            return jsonify(error=str(error)), error.status
        return render_template("error.html", message=str(error)), error.status

    def payload():
        if not is_api():
            return request.form
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            raise StoreError("Ожидается JSON-объект")
        return body

    def register_user(body):
        name = clean_text(body.get("name"), 2, 100, "Имя")
        email = normalize_email(body.get("email"))
        digest = bcrypt.hashpw(
            password_bytes(body.get("password")), bcrypt.gensalt(app.config["BCRYPT_ROUNDS"])
        )
        try:
            with db() as conn:
                uid = conn.execute(
                    "INSERT INTO users(name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, digest),
                ).lastrowid
        except sqlite3.IntegrityError as error:
            raise StoreError("Этот email уже используется", 409) from error
        return {"id": uid, "name": name, "email": email}

    def login_user(body):
        email = normalize_email(body.get("email"))
        raw = password_bytes(body.get("password"))
        user = db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        matches = bcrypt.checkpw(raw, user["password_hash"] if user else dummy_hash)
        if not matches or user is None:
            raise StoreError("Неверный email или пароль", 401)
        return user

    def find_products(q):
        # str.casefold supports Cyrillic, unlike SQLite's built-in NOCASE.
        products = db().execute("SELECT * FROM products ORDER BY id").fetchall()
        return [dict(p) for p in products if q.casefold() in p["name"].casefold()]

    def cart_items(uid):
        rows = db().execute(
            """SELECT c.product_id, c.quantity, p.name, p.price, p.stock
               FROM cart c JOIN products p ON p.id = c.product_id
               WHERE c.user_id = ? ORDER BY c.product_id""", (uid,),
        )
        return [dict(row) for row in rows]

    def add_to_cart(pid, quantity):
        pid, quantity = positive_int(pid), positive_int(quantity)
        uid = g.user["id"]
        with db() as conn:
            conn.execute("BEGIN IMMEDIATE")
            p = conn.execute("SELECT stock FROM products WHERE id = ?", (pid,)).fetchone()
            if p is None:
                raise StoreError("Товар не найден", 404)
            line = conn.execute(
                "SELECT quantity FROM cart WHERE user_id = ? AND product_id = ?", (uid, pid)
            ).fetchone()
            total = quantity + (line["quantity"] if line else 0)
            if total > p["stock"]:
                raise StoreError("Недостаточно товара", 409)
            conn.execute(
                """INSERT INTO cart(user_id, product_id, quantity) VALUES (?, ?, ?)
                   ON CONFLICT(user_id, product_id) DO UPDATE SET quantity = excluded.quantity""",
                (uid, pid, total),
            )

    def remove_from_cart(pid):
        pid = positive_int(pid)
        with db() as conn:
            conn.execute(
                "DELETE FROM cart WHERE user_id = ? AND product_id = ?", (g.user["id"], pid)
            )

    def place_order(body):
        address = clean_text(body.get("address"), 5, 250, "Адрес доставки")
        uid = g.user["id"]
        with db() as conn:
            conn.execute("BEGIN IMMEDIATE")
            items = cart_items(uid)
            if not items:
                raise StoreError("Корзина пуста", 409)
            total = cart_total(items)
            oid = conn.execute(
                "INSERT INTO orders(user_id, address, total) VALUES (?, ?, ?)", (uid, address, total)
            ).lastrowid
            for item in items:
                qty, pid = item["quantity"], item["product_id"]
                result = conn.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
                    (qty, pid, qty),
                )
                if result.rowcount != 1:
                    raise StoreError("Остатки изменились: проверьте корзину", 409)
                conn.execute(
                    "INSERT INTO order_items VALUES (?, ?, ?, ?, ?)",
                    (oid, pid, item["name"], qty, item["price"]),
                )
            conn.execute("DELETE FROM cart WHERE user_id = ?", (uid,))
        return oid

    def user_orders(oid=None):
        conn = db()
        if oid is None:
            rows = conn.execute(
                "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (g.user["id"],)
            )
        else:
            rows = conn.execute(
                "SELECT * FROM orders WHERE user_id = ? AND id = ?", (g.user["id"], oid)
            )
        result = []
        for row in rows:
            order = dict(row)
            order["products"] = [dict(item) for item in conn.execute(
                """SELECT product_id, name, quantity, price FROM order_items
                   WHERE order_id = ? ORDER BY product_id""", (row["id"],),
            )]
            result.append(order)
        return result

    @app.get("/api/products")
    @app.get("/")
    def catalog():
        q = request.args.get("q", "").strip()
        products = find_products(q)
        if is_api():
            return jsonify(products)
        return render_template("catalog.html", products=products, q=q)

    @app.post("/api/users/register")
    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if request.method == "GET":
            return render_template("auth.html", title="Регистрация", register=True)
        user = register_user(payload())
        if is_api():
            return jsonify(user), 201
        flash("Аккаунт создан")
        return redirect(url_for("signin"))

    @app.post("/api/users/login")
    @app.route("/login", methods=["GET", "POST"])
    def signin():
        if request.method == "GET":
            return render_template("auth.html", title="Вход", register=False)
        user = login_user(payload())
        if is_api():
            return jsonify(token=new_token(user["id"], "api"))
        session.clear()
        session["token"] = new_token(user["id"], "web")
        return redirect(url_for("catalog"))

    @app.post("/logout")
    @require_user
    def logout():
        session.clear()
        return redirect(url_for("catalog"))

    @app.get("/api/cart/")
    @app.get("/cart")
    @require_user
    def basket():
        items = cart_items(g.user["id"])
        total = cart_total(items)
        if is_api():
            return jsonify(items=items, total=total)
        return render_template("basket.html", items=items, total=total)

    @app.post("/cart/add/<int:product_id>")
    @require_user
    def basket_add(product_id):
        add_to_cart(product_id, 1)
        return redirect(url_for("basket"))

    @app.post("/api/cart/add")
    @require_user
    def api_cart_add():
        body = payload()
        add_to_cart(body.get("product_id"), body.get("quantity", 1))
        return jsonify(items=cart_items(g.user["id"])), 201

    @app.delete("/api/cart/<int:product_id>")
    @app.post("/cart/remove/<int:product_id>")
    @require_user
    def basket_remove(product_id):
        remove_from_cart(product_id)
        if is_api():
            return "", 204
        return redirect(url_for("basket"))

    @app.post("/api/orders/place")
    @app.route("/checkout", methods=["GET", "POST"])
    @require_user
    def checkout():
        if request.method == "GET":
            return render_template("checkout.html")
        oid = place_order(payload())
        if is_api():
            return jsonify(user_orders(oid)[0]), 201
        return redirect(url_for("order_placed", order_id=oid))

    @app.get("/orders/<int:order_id>")
    @require_user
    def order_placed(order_id):
        orders = user_orders(positive_int(order_id))
        if not orders:
            raise StoreError("Заказ не найден", 404)
        return render_template("placed.html", order=orders[0])

    @app.get("/api/orders/")
    @require_user
    def order_history():
        return jsonify(user_orders())

    return app
