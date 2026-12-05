<<<<<<< HEAD
# GreenLeaf-Grocers-Inventory-Sales-Project
GreenLeaf Grocers – Inventory &amp; Sales Management System is a Python Flask-based web application with an interactive analytics dashboard. It helps retail stores manage products, track inventory, automate billing, update stock after sales, monitor low-stock and expiry alerts, and generate daily and monthly sales reports.
=======
# GreenLeaf Grocers — Inventory & Sales Management

A Flask + SQLite retail management application with role-based login, product CRUD, multi-item billing, automatic stock deduction, low-stock/expiry alerts, CSV import/export, and sales analytics.

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed_data.py
python app.py
```
Open http://127.0.0.1:5000

## Demo accounts
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Cashier | `cashier` | `cashier123` |

Change demo passwords and set a strong `SECRET_KEY` before deployment.

## Main features
- Admin: create/edit/delete/search products, import product CSV, view analytics and export sales CSV.
- Cashier: create bills; admin and cashier can view inventory and dashboard.
- Billing validates positive quantities and available stock; stock updates and sale records are committed together.
- Dashboard: today's revenue, bill count, average bill value, product count, low-stock list and 15-day expiry list.
- Reports: date-filtered daily revenue, top products, category sales, and slow-moving products (30-day window).
- Bill page is printer-friendly; use browser Print → Save as PDF.

## CSV import format
Required headers: `name,category,unit_price,stock_qty,reorder_level,expiry_date`
Use ISO dates (`YYYY-MM-DD`) or leave expiry_date blank.

## Tests
```powershell
pytest -q
```
Tests use a temporary SQLite database.

## Project structure
```
app.py                 Flask routes and access control
database.py            SQLite schema and connection helpers
reports.py             Analytics queries
seed_data.py           Reproducible demo data generator
templates/             Jinja pages
static/style.css       Responsive styling
tests/                 Unit and route tests
```

## Design notes
Tables are separated into users, products, suppliers, sales and sale_items. Sale items reference products and sales; users are referenced by sales. Passwords are stored as Werkzeug hashes. SQLite foreign keys and CHECK constraints protect core data integrity.

## Limitations / production hardening
This is an educational starter project. Add CSRF protection, rate limiting, audit logging, stronger secret management, database migrations, and transactional concurrency controls before production use. Stock quantities in seeded demo data are not decremented to reconcile historical seeded sales.
>>>>>>> be072b7 (Initial commit: GreenLeaf Grocers Inventory and Sales Management System)
