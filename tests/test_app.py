
import db


def get_menu_item_ids(client):
    # Retrieve available menu item IDs from the test database.
    with client.application.app_context():
        items = db.get_db().execute(
            """
            SELECT id
            FROM menu_items
            WHERE available = 1
            ORDER BY id
            """
        ).fetchall()

    return [item["id"] for item in items]


def login_as_customer(client):
    return client.post(
        "/login",
        data={
            "username": "testcustomer",
            "password": "test-pass"
        }
    )


def login_as_staff(client):
    return client.post(
        "/login",
        data={
            "username": "teststaff",
            "password": "test-pass"
        }
    )


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200


def test_menu_page_loads(client):
    response = client.get("/menu")
    assert response.status_code == 200


def test_customer_can_create_order(client):
    login_as_customer(client)

    item_ids = get_menu_item_ids(client)
    assert item_ids, "The test database should contain menu items."

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "No onions",
            f"quantity-{item_ids[0]}": "1"
        }
    )

    assert response.status_code == 302
    assert "/confirmation/" in response.headers["Location"]


def test_staff_can_access_kitchen(client):
    login_as_staff(client)

    response = client.get("/kitchen")
    assert response.status_code == 200


def test_customer_cannot_access_kitchen(client):
    login_as_customer(client)

    response = client.get("/kitchen")
    assert response.status_code == 403


def test_logged_out_user_cannot_create_order(client):
    item_ids = get_menu_item_ids(client)
    assert item_ids

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "",
            f"quantity-{item_ids[0]}": "1"
        }
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_order_rejects_blank_customer_name(client):
    login_as_customer(client)

    item_ids = get_menu_item_ids(client)
    assert item_ids

    response = client.post(
        "/order/new",
        data={
            "customer-name": "   ",
            "instructions": "",
            f"quantity-{item_ids[0]}": "1"
        }
    )

    assert response.status_code == 200
    assert b"Customer name is required." in response.data


def test_order_rejects_quantity_above_limit(client):
    login_as_customer(client)

    item_ids = get_menu_item_ids(client)
    assert item_ids

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "",
            f"quantity-{item_ids[0]}": "21"
        }
    )

    assert response.status_code == 200
    assert b"between 0 and 20" in response.data

def test_order_rejects_non_numeric_quantity(client):
    login_as_customer(client)

    item_ids = get_menu_item_ids(client)
    assert item_ids

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "",
            f"quantity-{item_ids[0]}": "abc"
        }
    )

    assert response.status_code == 200
    assert b"must be a whole number" in response.data


def test_order_page_shows_all_available_menu_items(client):
    login_as_customer(client)

    with client.application.app_context():
        items = db.get_db().execute(
            """
            SELECT name
            FROM menu_items
            WHERE available = 1
            """
        ).fetchall()

    response = client.get("/order/new")

    assert response.status_code == 200

    for item in items:
        assert item["name"].encode() in response.data


def test_order_rejects_customer_name_over_100_characters(client):
    login_as_customer(client)
    item_ids = get_menu_item_ids(client)
    assert item_ids

    response = client.post(
        "/order/new",
        data={
            "customer-name": "A" * 101,
            "instructions": "",
            f"quantity-{item_ids[0]}": "1"
        }
    )

    assert response.status_code == 200
    assert b"Customer name cannot exceed 100 characters." in response.data


def test_menu_item_rejects_nan_price(client):
    login_as_staff(client)

    response = client.post(
        "/admin/menu/new",
        data={
            "name": "Invalid Price Item",
            "category": "Food",
            "description": "Test item",
            "price": "nan"
        }
    )

    assert response.status_code == 200
    assert b"Price must be at least $0.01" in response.data


def test_menu_item_rejects_price_below_one_cent(client):
    login_as_staff(client)

    response = client.post(
        "/admin/menu/new",
        data={
            "name": "Tiny Price Item",
            "category": "Food",
            "description": "Test item",
            "price": "0.001"
        }
    )

    assert response.status_code == 200
    assert b"Price must be at least $0.01" in response.data

