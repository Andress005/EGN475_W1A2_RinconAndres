
import os
from flask import Flask, render_template, abort, request, redirect, url_for, flash
import db

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "dev-secret-key-change-before-deployment"
)

# SQLite database configuration
app.config["DATABASE"] = os.path.join(
    app.instance_path,
    "cafe.sqlite"
)

os.makedirs(app.instance_path, exist_ok=True)

# Register database helpers
db.init_app(app)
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

    if price is None or price <= 0 or price > 50:
        errors.append("Price must be greater than $0 and at most $50.")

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
@app.route("/order/new")
def new_order():
    total_cents = sum(
        item["quantity"] * item["price_cents"]
        for item in SAMPLE_ORDER_ITEMS
    )

    return render_template(
        "order.html",
        order_items=SAMPLE_ORDER_ITEMS,
        customer="Alex Rodriguez",
        total_cents=total_cents
    )

# Kitchen board
@app.route("/kitchen")
def kitchen():
    return render_template(
        "kitchen.html",
        orders=SAMPLE_KITCHEN_ORDERS
    )


# Order history
@app.route("/orders")
def orders():
    return render_template(
        "history.html",
        orders=SAMPLE_ORDERS
    )


# Order confirmation
@app.route("/confirmation")
def confirmation():
    return render_template("confirmation.html")


# Menu administration
@app.route("/menu-admin")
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


if __name__ == "__main__":
    app.run(debug=True)
