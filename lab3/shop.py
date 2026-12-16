from secrets import token_hex

from flask import Flask, flash, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

PRODUCTS = {"Блокнот": 320, "Карандаш": 70, "Пенал": 480}


def search(query):
    return [name for name in PRODUCTS if query.strip().casefold() in name.casefold()]


def total(cart):
    return sum(PRODUCTS[item] for item in cart)


def create_app():
    app = Flask(__name__)
    app.secret_key = token_hex(32)
    users = {}
    orders = []

    @app.get("/")
    def index():
        cart = session.get("cart", [])
        query = request.args.get("q", "")
        return render_template(
            "index.html",
            items=search(query),
            prices=PRODUCTS,
            query=query,
            cart=cart,
            amount=total(cart),
        )

    @app.post("/account")
    def account():
        user = request.form["user"].strip()
        password = request.form["password"]
        if not user or len(password) < 8:
            flash("Введите имя и пароль от 8 символов")
        elif request.form["action"] == "register":
            if user in users:
                flash("Имя занято")
            else:
                users[user] = generate_password_hash(password)
                flash("Аккаунт создан")
        elif user in users and check_password_hash(users[user], password):
            session.clear()
            session["user"] = user
        else:
            flash("Ошибка входа")
        return redirect("/")

    @app.post("/add")
    def add():
        item = request.form["item"]
        if "user" not in session or item not in PRODUCTS:
            return "", 400
        session["cart"] = session.get("cart", []) + [item]
        return redirect("/")

    @app.post("/checkout")
    def checkout():
        if not session.get("user") or not session.get("cart"):
            return "", 400
        cart = session.pop("cart")
        orders.append((session["user"], cart, total(cart)))
        flash(f"Заказ №{len(orders)} оформлен на {total(cart)} ₽")
        return redirect("/")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect("/")

    return app
