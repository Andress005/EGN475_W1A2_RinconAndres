import math
import os
import sqlite3
from functools import wraps

from flask import (
    Flask, render_template, abort, request,
    redirect, url_for, flash, session, g
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import db

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")


# SQLite database configuration
app.config["DATABASE"] = os.path.join(
    app.instance_path,
    "cafe.sqlite"
)

os.makedirs(app.instance_path, exist_ok=True)

# Register database helpers
db.init_app(app)

# Load the logged-in user before each request
@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")

    if user_id is None:
        g.user = None
    else:
        g.user = db.get_db().execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()


# Require users to be logged in
def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))

        return view(**kwargs)

    return wrapped_view


# Require staff access
def staff_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user["role"] != "staff":
            abort(403)

        return view(**kwargs)

    return wrapped_view



def validate_menu_item(form):
    errors = []

    name = form.get("name", "").strip()
    category = form.get("category", "").strip()
    price = form.get("price", type=float)

    allowed_categories = ["Food", "Drinks", "Pastries"]

    if not name:
        errors.append("Menu item name is required.")

    if category not in allowed_categories:
        errors.append("Please select a valid category.")

    if (
        price is None
        or not math.isfinite(price)
        or price < 0.01
        or price > 50
    ):
        errors.append("Price must be at least $0.01 and at most $50.")

    if len(name) > 50:
        errors.append("Menu item name cannot exceed 50 characters.")

    return errors

# Sample menu data
SAMPLE_ITEMS = [
    {
        "id": 1,
        "name": "Café con Leche",
        "category": "Drinks",
        "description": "Traditional Cuban coffee with steamed milk.",
        "price_cents": 350
    },
    {
        "id": 2,
        "name": "Cuban Sandwich",
        "category": "Food",
        "description": "Roasted pork, ham, Swiss cheese, pickles, and mustard.",
        "price_cents": 850
    },
    {
        "id": 3,
        "name": "Guava Pastelito",
        "category": "Pastries",
        "description": "Flaky pastry filled with sweet guava.",
        "price_cents": 250
    },
    {
        "id": 4,
        "name": "Cuban Toast",
        "category": "Food",
        "description": "Fresh Cuban bread toasted with butter.",
        "price_cents": 200
    },
    {
        "id": 5,
        "name": "Cortadito",
        "category": "Drinks",
        "description": "Strong Cuban espresso with a touch of steamed milk.",
        "price_cents": 275
    },
    {
        "id": 6,
        "name": "Ham Croqueta",
        "category": "Food",
        "description": "Traditional Cuban ham croquette.",
        "price_cents": 175
    }
]


# Sample kitchen orders
SAMPLE_KITCHEN_ORDERS = [
    {
        "id": 1001,
        "customer": "Alex Rodriguez",
        "items": "Cuban Sandwich, 2 Pastelitos, Coffee",
        "status": "Preparing"
    },
    {
        "id": 1002,
        "customer": "Maria Lopez",
        "items": "2 Cuban Toast, Café con Leche",
        "status": "Pending"
    },
    {
        "id": 1003,
        "customer": "David Perez",
        "items": "3 Pastelitos, 2 Coffees",
        "status": "Ready"
    },
    {
        "id": 1004,
        "customer": "Sofia Garcia",
        "items": "Cuban Sandwich",
        "status": "Preparing"
    }
]


# Sample order history
SAMPLE_ORDERS = [
    {
        "id": 1001,
        "date": "October 29, 2026",
        "items": "Cuban Sandwich, Coffee, Pastelitos",
        "total_cents": 1700,
        "status": "Preparing"
    },
    {
        "id": 998,
        "date": "October 27, 2026",
        "items": "Café con Leche, Cuban Toast",
        "total_cents": 550,
        "status": "Completed"
    },
    {
        "id": 992,
        "date": "October 24, 2026",
        "items": "2 Cuban Sandwiches",
        "total_cents": 1700,
        "status": "Completed"
    }
]

#Sample order items
SAMPLE_ORDER_ITEMS = [
    {"name": "Café con Leche", "quantity": 1, "price_cents": 350},
    {"name": "Guava Pastelito", "quantity": 2, "price_cents": 250},
    {"name": "Cuban Sandwich", "quantity": 1, "price_cents": 850}
]


# Home page
@app.route("/")
def index():
    return render_template("index.html")

## Customer registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        errors = []

        if not username:
            errors.append("Username is required.")
        elif len(username) < 8:
            errors.append("Username must be at least 8 characters long.")

        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")

        if errors:
            return render_template(
                "register.html",
                errors=errors,
                username=username
            )

        database = db.get_db()

        try:
            database.execute(
                """
                INSERT INTO users (username, password_hash, role)
                VALUES (?, ?, 'customer')
                """,
                (username, generate_password_hash(password))
            )
            database.commit()

        except sqlite3.IntegrityError:
            errors.append("That username is already taken.")
            return render_template(
                "register.html",
                errors=errors,
                username=username
            )

        flash("Registration successful. You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", errors=[], username="")


# User login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = db.get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if user is None or not check_password_hash(
            user["password_hash"], password
        ):
            flash("Invalid username or password.", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]

            flash("You have logged in successfully.", "success")

            if user["role"] == "staff":
                return redirect(url_for("menu_admin"))

            return redirect(url_for("index"))

    return render_template("login.html")


# User logout
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()

    flash("You have logged out successfully.", "success")
    return redirect(url_for("index"))

# Menu page
@app.route("/menu")
def menu():
    database = db.get_db()

    items = database.execute(
        """
        SELECT id, name, category, description, price_cents
        FROM menu_items
        WHERE available = 1
        ORDER BY name
        """
    ).fetchall()

    return render_template("menu.html", items=items)

# Individual menu item
@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    database = db.get_db()

    item = database.execute(
        "SELECT * FROM menu_items WHERE id = ?",
        (item_id,)
    ).fetchone()

    if item is None:
        abort(404, description="Menu item not found.")

    return render_template("item.html", item=item)


# New order page


# New order page


@app.route("/order/new", methods=["GET", "POST"])
@login_required
def new_order():
    errors = []
    instructions = ""

    database = db.get_db()

    menu_items = database.execute(
        """
        SELECT id, name, price_cents
        FROM menu_items
        WHERE available = 1
        ORDER BY name
        """
    ).fetchall()

    quantities = {
        str(item["id"]): "0"
        for item in menu_items
    }

    customer = g.user["username"]

    if request.method == "POST":
        customer = request.form.get("customer-name", "").strip()
        instructions = request.form.get("instructions", "").strip()

        if not customer:
            errors.append("Customer name is required.")

        if len(customer) > 100:
            errors.append("Customer name cannot exceed 100 characters.")

        selected_items = []

        for item in menu_items:
            item_id = str(item["id"])
            quantity = request.form.get(f"quantity-{item_id}", "0")
            quantities[item_id] = quantity

            try:
                quantity_value = int(quantity)

                if quantity_value < 0 or quantity_value > 20:
                    errors.append(
                        f"Quantity for {item['name']} must be between 0 and 20."
                    )
                elif quantity_value > 0:
                    selected_items.append({
                        "menu_item_id": item["id"],
                        "name": item["name"],
                        "quantity": quantity_value,
                        "price_cents": item["price_cents"]
                    })

            except (ValueError, TypeError):
                errors.append(
                    f"Quantity for {item['name']} must be a whole number."
                )

        if not selected_items and not errors:
            errors.append("Please select at least one menu item.")

        if not errors:
            cursor = database.execute(
                """
                INSERT INTO orders (user_id, customer_name, status, notes)
                VALUES (?, ?, ?, ?)
                """,
                (g.user["id"], customer, "Received", instructions)
            )

            order_id = cursor.lastrowid

            for item in selected_items:
                database.execute(
                    """
                    INSERT INTO order_items
                    (order_id, menu_item_id, quantity)
                    VALUES (?, ?, ?)
                    """,
                    (
                        order_id,
                        item["menu_item_id"],
                        item["quantity"]
                    )
                )

            database.commit()

            flash("Order submitted successfully.", "success")

            return redirect(
                url_for("confirmation", order_id=order_id)
            )

    order_items = []

    for item in menu_items:
        display_item = dict(item)
        display_item["quantity"] = quantities.get(
            str(item["id"]), "0"
        )
        order_items.append(display_item)

    total_cents = sum(
        int(item["quantity"]) * item["price_cents"]
        for item in order_items
        if item["quantity"].isdigit()
    )

    return render_template(
        "order.html",
        order_items=order_items,
        customer=customer,
        total_cents=total_cents,
        errors=errors,
        quantities=quantities,
        instructions=instructions
    )

@login_required
def new_order():
    errors = []
    instructions = ""

    quantities = {
        str(index): str(item["quantity"])
        for index, item in enumerate(SAMPLE_ORDER_ITEMS)
    }

    customer = g.user["username"]

    if request.method == "POST":
        customer = request.form.get("customer-name", "").strip()
        instructions = request.form.get("instructions", "").strip()

        if not customer:
            errors.append("Customer name is required.")

        for index, item in enumerate(SAMPLE_ORDER_ITEMS):
            quantity = request.form.get(f"quantity-{index}", "")

            try:
                quantity_value = int(quantity)

                if quantity_value < 1 or quantity_value > 20:
                    errors.append(
                        f"Quantity for {item['name']} must be between 1 and 20."
                    )
            except ValueError:
                errors.append(
                    f"Quantity for {item['name']} must be a whole number."
                )

            quantities[str(index)] = quantity

        if not errors:
            database = db.get_db()
            database_items = []

            # Find the matching menu item IDs in SQLite
            for index, item in enumerate(SAMPLE_ORDER_ITEMS):
                menu_item = database.execute(
                    "SELECT id FROM menu_items WHERE name = ?",
                    (item["name"],)
                ).fetchone()

                if menu_item is None:
                    errors.append(
                        f"{item['name']} could not be found in the menu."
                    )
                    break

                database_items.append({
                    "menu_item_id": menu_item["id"],
                    "quantity": int(quantities[str(index)])
                })

            if not errors:
                cursor = database.execute(
                    """
                    INSERT INTO orders (user_id, customer_name, status, notes)
                    VALUES (?, ?, ?, ?)
                    """,
                    (g.user["id"], customer, "Received", instructions)
                )

                order_id = cursor.lastrowid

                for item in database_items:
                    database.execute(
                        """
                        INSERT INTO order_items
                        (order_id, menu_item_id, quantity)
                        VALUES (?, ?, ?)
                        """,
                        (
                            order_id,
                            item["menu_item_id"],
                            item["quantity"]
                        )
                    )

                database.commit()

                flash("Order submitted successfully.", "success")
                return redirect(
                    url_for("confirmation", order_id=order_id)
                )

    order_items = []

    for index, item in enumerate(SAMPLE_ORDER_ITEMS):
        display_item = item.copy()

        try:
            display_item["quantity"] = int(quantities[str(index)])
        except ValueError:
            display_item["quantity"] = item["quantity"]

        order_items.append(display_item)

    total_cents = sum(
        item["quantity"] * item["price_cents"]
        for item in order_items
    )

    return render_template(
        "order.html",
        order_items=order_items,
        customer=customer,
        total_cents=total_cents,
        errors=errors,
        quantities=quantities,
        instructions=instructions
    )


# Kitchen board
@app.route("/kitchen")
@login_required
@staff_required
def kitchen():
    database = db.get_db()

    orders = database.execute(
        """
        SELECT
            orders.id,
            orders.customer_name AS customer,
            orders.status,
            orders.created_at,
            GROUP_CONCAT(
                order_items.quantity || ' x ' || menu_items.name,
                ', '
            ) AS items
        FROM orders
        JOIN order_items ON orders.id = order_items.order_id
        JOIN menu_items ON order_items.menu_item_id = menu_items.id
        GROUP BY orders.id
        ORDER BY
            CASE
                WHEN orders.status IN ('Received', 'Pending') THEN 0
                WHEN orders.status = 'Preparing' THEN 1
                ELSE 2
            END,
            orders.created_at ASC
        """
    ).fetchall()

    return render_template("kitchen.html", orders=orders)


# Update kitchen order status
@app.route("/kitchen/<int:order_id>/status", methods=["POST"])
@login_required
@staff_required
def update_order_status(order_id):
    database = db.get_db()

    order = database.execute(
        "SELECT status FROM orders WHERE id = ?",
        (order_id,)
    ).fetchone()

    if order is None:
        abort(404)

    if order["status"] in ("Received", "Pending"):
        new_status = "Preparing"
    elif order["status"] == "Preparing":
        new_status = "Ready"
    else:
        flash("This order is already ready.", "info")
        return redirect(url_for("kitchen"))

    database.execute(
        "UPDATE orders SET status = ? WHERE id = ?",
        (new_status, order_id)
    )
    database.commit()

    flash(f"Order #{order_id} updated to {new_status}.", "success")

    return redirect(url_for("kitchen"))


# Order history

@app.route("/orders")
@login_required
def orders():
    database = db.get_db()

    orders = database.execute(
        """
        SELECT
            orders.id,
            orders.customer_name,
            orders.created_at AS date,
            orders.status,
            SUM(menu_items.price_cents * order_items.quantity) AS total_cents
        FROM orders
        JOIN order_items ON orders.id = order_items.order_id
        JOIN menu_items ON order_items.menu_item_id = menu_items.id
        WHERE orders.user_id = ?
        GROUP BY orders.id
        ORDER BY orders.created_at DESC
        """,
        (g.user["id"],)
    ).fetchall()

    order_history = []

    for order in orders:
        items = database.execute(
            """
            SELECT
                menu_items.name,
                order_items.quantity,
                menu_items.price_cents
            FROM order_items
            JOIN menu_items ON order_items.menu_item_id = menu_items.id
            WHERE order_items.order_id = ?
            """,
            (order["id"],)
        ).fetchall()

        order_history.append({
            "id": order["id"],
            "customer_name": order["customer_name"],
            "date": order["date"],
            "status": order["status"],
            "total_cents": order["total_cents"],
            "items": items
        })

    return render_template(
        "history.html",
        orders=order_history
    )



# Order confirmation
@app.route("/confirmation/<int:order_id>")
@login_required
def confirmation(order_id):
    database = db.get_db()

    order = database.execute(
        """
        SELECT
            orders.id,
            orders.customer_name,
            orders.status,
            orders.created_at,
            SUM(menu_items.price_cents * order_items.quantity) AS total_cents
        FROM orders
        JOIN order_items ON orders.id = order_items.order_id
        JOIN menu_items ON order_items.menu_item_id = menu_items.id
        WHERE orders.id = ? AND orders.user_id = ?
        GROUP BY orders.id
        """,
        (order_id, g.user["id"])
    ).fetchone()

    if order is None:
        abort(404, description="Order not found.")

    order_items = database.execute(
        """
        SELECT
            menu_items.name,
            order_items.quantity,
            menu_items.price_cents
        FROM order_items
        JOIN menu_items ON order_items.menu_item_id = menu_items.id
        WHERE order_items.order_id = ?
        """,
        (order_id,)
    ).fetchall()

    return render_template(
        "confirmation.html",
        order=order,
        order_items=order_items
    )

# Menu administration
@app.route("/menu-admin")
@login_required
@staff_required
def menu_admin():
    database = db.get_db()

    items = database.execute(
        "SELECT * FROM menu_items ORDER BY name"
    ).fetchall()

    return render_template(
        "menu-admin.html",
        items=items
    )


@app.route("/admin/menu/new", methods=["GET", "POST"])
@login_required
@staff_required
def new_menu_item():
    if request.method == "POST":
        errors = validate_menu_item(request.form)

        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", type=float)

        if errors:
            return render_template(
                "new-menu-item.html",
                errors=errors,
                values=request.form
            )

        price_cents = round(price * 100)

        database = db.get_db()

        database.execute(
            """
            INSERT INTO menu_items
            (name, category, description, price_cents, available)
            VALUES (?, ?, ?, ?, 1)
            """,
            (name, category, description, price_cents)
        )

        database.commit()

        flash("Menu item added successfully.", "success")
        return redirect(url_for("menu_admin"))

    return render_template(
        "new-menu-item.html",
        errors=[],
        values={}
    )

@app.route("/admin/menu/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
@staff_required
def edit_menu_item(item_id):
    database = db.get_db()

    item = database.execute(
        "SELECT * FROM menu_items WHERE id = ?",
        (item_id,)
    ).fetchone()

    if item is None:
        abort(404, description="Menu item not found.")

    if request.method == "POST":
        errors = validate_menu_item(request.form)

        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", type=float)

        if errors:
            values = request.form
            return render_template(
                "edit-menu-item.html",
                item=item,
                errors=errors,
                values=values
            )

        price_cents = round(price * 100)

        database.execute(
            """
            UPDATE menu_items
            SET name = ?, category = ?, description = ?, price_cents = ?
            WHERE id = ?
            """,
            (name, category, description, price_cents, item_id)
        )

        database.commit()

        flash("Menu item updated successfully.", "success")
        return redirect(url_for("menu_admin"))

    return render_template(
        "edit-menu-item.html",
        item=item,
        errors=[],
        values={}
    )

@app.route("/admin/menu/<int:item_id>/delete", methods=["POST"])
@login_required
@staff_required
def delete_menu_item(item_id):
    database = db.get_db()

    item = database.execute(
        "SELECT * FROM menu_items WHERE id = ?",
        (item_id,)
    ).fetchone()

    if item is None:
        abort(404, description="Menu item not found.")

    ordered_item = database.execute(
        """
        SELECT id
        FROM order_items
        WHERE menu_item_id = ?
        LIMIT 1
        """,
        (item_id,)
    ).fetchone()

    if ordered_item:
        database.execute(
            "UPDATE menu_items SET available = 0 WHERE id = ?",
            (item_id,)
        )
        flash(
            "This item has been ordered before, so it was marked unavailable instead of deleted.",
            "warning"
        )
    else:
        database.execute(
            "DELETE FROM menu_items WHERE id = ?",
            (item_id,)
        )
        flash("Menu item deleted successfully.", "success")

    database.commit()

    return redirect(url_for("menu_admin"))

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
