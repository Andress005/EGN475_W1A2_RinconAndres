# Café Calle Ocho – Ordering Management System

**Course:** EGN475  
**Project:** Café Calle Ocho  
**Project Option:** Option A – Café Ordering Management System  
**Business:** Café Calle Ocho – Little Havana, Miami, Florida  
**Live Application:** https://apipe05.pythonanywhere.com  
**GitHub Repository:** https://github.com/Andress005/EGN475_W1A2_RinconAndres

## 1. Project Overview

Café Calle Ocho is a web-based ordering management system designed for a small Cuban café located in Little Havana, Miami. The application allows customers to browse a digital menu, register for an account, log in, and place food and drink orders.

The system also provides authorized staff members with a kitchen dashboard where they can review incoming orders, update order statuses, and manage menu items.

The project was developed using Flask, Python, SQLite, HTML, Jinja templates, and Pico CSS. It is deployed through PythonAnywhere and is accessible from desktop and mobile browsers.

## 2. Problem Statement

Café Calle Ocho needs an organized way to manage customer orders and coordinate food preparation between customers and kitchen employees.

A manual ordering process can create confusion, delays, and uncertainty about order status. This application addresses those problems by providing a centralized system for ordering, tracking, and managing café operations.

## 3. Target Users

### Customer – Marta Rodriguez

- Browse available food and drinks.
- Register and log in securely.
- Place orders online.
- Review order information and order history.
- Check order progress.

### Kitchen Employee – Carlos Martinez

- Log in using a staff account.
- View incoming customer orders.
- Review order details and special instructions.
- Update order statuses.
- Manage menu items and availability.

## 4. Application Features

### Customer Features

1. Customer registration and login.
2. Password hashing for account security.
3. Digital menu with descriptions and prices.
4. Menu category navigation.
5. Order placement and confirmation.
6. Customer order history.
7. Order status tracking.

### Staff Features

1. Staff authentication and role-based access.
2. Kitchen dashboard displaying customer orders.
3. Order status management.
4. Menu administration.
5. Ability to add, edit, and remove menu items.
6. Menu availability management.

### Database Features

The application uses SQLite to store information persistently.

The database includes four main tables:

- `users` – Customer and staff accounts.
- `menu_items` – Food and drink information.
- `orders` – Customer order records.
- `order_items` – Individual items associated with each order.

Passwords are stored as password hashes rather than plain text.

## 5. Technologies Used

- Python 3
- Flask
- SQLite
- Jinja2
- HTML5
- CSS3
- Pico CSS
- Werkzeug password hashing
- Git and GitHub
- PyCharm
- PythonAnywhere
- Pytest

## 6. Application Screenshots

Add at least four screenshots demonstrating the completed application.

Suggested screenshots:

1. Homepage and navigation.
2. Customer menu and ordering page.
3. Customer order confirmation or order history.
4. Staff kitchen dashboard.
5. Staff menu administration.
6. Application displayed on a mobile phone.

Store the screenshots in a folder named `screenshots/` in the project repository.

Example Markdown format:

![Café Calle Ocho Homepage](screenshots/homepage.png)

![Customer Menu](screenshots/customer-menu.png)

![Order Confirmation](screenshots/order-confirmation.png)

![Kitchen Dashboard](screenshots/kitchen-dashboard.png)

![Menu Administration](screenshots/menu-administration.png)

![Mobile Application](screenshots/mobile-view.png)

## 7. Live Deployment

The application is deployed using PythonAnywhere.

**Live URL:** https://apipe05.pythonanywhere.com

Deployment configuration:

- Python version: 3.12
- Framework: Flask
- Web hosting: PythonAnywhere
- Database: SQLite
- Virtual environment: `egn475-venv`
- Application entry point: `app.py`
- WSGI entry point: `application`

The application was tested using desktop browsers, mobile browsers, private/incognito browsing, and an external tester.

**Note:** The free PythonAnywhere account has hosting limitations. The application may need to be reactivated after extended inactivity.

## 8. Running the Application Locally

### Requirements

- Python 3
- Git
- pip

### Step 1 – Clone the Repository

```bash
git clone https://github.com/Andress005/EGN475_W1A2_RinconAndres.git
cd EGN475_W1A2_RinconAndres
```

### Step 2 – Create and Activate a Virtual Environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3 – Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 – Configure Environment Variables

Set a secret key and a staff password in your terminal. Use your own private values.

macOS/Linux:

```bash
export SECRET_KEY="your-private-secret-key"
export STAFF_PASSWORD="your-private-staff-password"
```

### Step 5 – Initialize the Database

Create the instance directory if it does not exist:

```bash
mkdir -p instance
```

Create the database and load the schema:

```bash
sqlite3 instance/cafe.sqlite < schema.sql
```

Initialize the staff account:

```bash
flask --app app init-db
```

### Step 6 – Run the Application

```bash
flask --app app run --debug
```

Open the following address:

http://127.0.0.1:5000

### Step 7 – Run Automated Tests

```bash
python -m pytest
```

## 9. Demo Accounts

The application supports two account roles.

| Account | Username | Password |
|---|---|---|
| Staff | `admin` | Use the staff demo password provided separately |
| Customer | Create a customer account using the registration page | Use the password created during registration |

**Important:** Demo passwords should be provided separately for grading and should never be committed to the public repository. Use dedicated test accounts and passwords rather than personal credentials.

## 10. Testing

The application was tested to verify its main functionality.

Testing included:

- Customer registration and authentication.
- Staff authentication.
- Menu display and navigation.
- Customer order placement.
- Order confirmation and history.
- Kitchen dashboard functionality.
- Order status updates