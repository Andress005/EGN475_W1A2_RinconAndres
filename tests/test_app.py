
def test_home_page_loads(client):
    response = client.get("/")

    assert response.status_code == 200


def test_menu_page_loads(client):
    response = client.get("/menu")

    assert response.status_code == 200


def test_customer_can_create_order(client):
    # Log in as a customer
    client.post(
        "/login",
        data={
            "username": "testcustomer",
            "password": "test-pass"
        }
    )

    # Submit a valid order
    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "No onions",
            "quantity-0": "1",
            "quantity-1": "2",
            "quantity-2": "1"
        }
    )

    assert response.status_code == 302
    assert "/confirmation/" in response.headers["Location"]


def test_staff_can_access_kitchen(client):
    # Log in as a staff member
    client.post(
        "/login",
        data={
            "username": "teststaff",
            "password": "test-pass"
        }
    )

    response = client.get("/kitchen")

    assert response.status_code == 200


def test_customer_cannot_access_kitchen(client):
    # A customer should not have access to staff pages.
    client.post(
        "/login",
        data={
            "username": "testcustomer",
            "password": "test-pass"
        }
    )

    response = client.get("/kitchen")

    assert response.status_code == 403


def test_logged_out_user_cannot_create_order(client):
    # Users must log in before creating an order.
    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "",
            "quantity-0": "1",
            "quantity-1": "1",
            "quantity-2": "1"
        }
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_order_rejects_blank_customer_name(client):
    # A customer name containing only spaces should be rejected.
    client.post(
        "/login",
        data={
            "username": "testcustomer",
            "password": "test-pass"
        }
    )

    response = client.post(
        "/order/new",
        data={
            "customer-name": "   ",
            "instructions": "",
            "quantity-0": "1",
            "quantity-1": "1",
            "quantity-2": "1"
        }
    )

    assert response.status_code == 200
    assert b"Customer name is required." in response.data


def test_order_rejects_quantity_above_limit(client):
    # The maximum permitted quantity is 20.
    client.post(
        "/login",
        data={
            "username": "testcustomer",
            "password": "test-pass"
        }
    )

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Test Customer",
            "instructions": "",
            "quantity-0": "21",
            "quantity-1": "1",
            "quantity-2": "1"
        }
    )

    assert response.status_code == 200
    assert b"between 1 and 20" in response.data
