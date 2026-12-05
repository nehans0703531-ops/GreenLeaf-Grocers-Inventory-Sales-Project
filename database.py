import sqlite3, os
from werkzeug.security import generate_password_hash

def get_db(path):
    con=sqlite3.connect(path)
    con.row_factory=sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con

def init_db(path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    con=get_db(path)
    con.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      user_id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','cashier')));
    CREATE TABLE IF NOT EXISTS products(
      product_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, category TEXT NOT NULL,
      unit_price REAL NOT NULL CHECK(unit_price>=0), stock_qty INTEGER NOT NULL CHECK(stock_qty>=0),
      reorder_level INTEGER NOT NULL CHECK(reorder_level>=0), expiry_date TEXT);
    CREATE TABLE IF NOT EXISTS suppliers(
      supplier_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT, email TEXT);
    CREATE TABLE IF NOT EXISTS sales(
      sale_id INTEGER PRIMARY KEY AUTOINCREMENT, sale_date TEXT NOT NULL, sale_time TEXT NOT NULL,
      user_id INTEGER NOT NULL REFERENCES users(user_id), total_amount REAL NOT NULL CHECK(total_amount>=0));
    CREATE TABLE IF NOT EXISTS sale_items(
      sale_item_id INTEGER PRIMARY KEY AUTOINCREMENT, sale_id INTEGER NOT NULL REFERENCES sales(sale_id),
      product_id INTEGER NOT NULL REFERENCES products(product_id), quantity INTEGER NOT NULL CHECK(quantity>0),
      price REAL NOT NULL CHECK(price>=0));
    """)
    if not con.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        con.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                    ("admin",generate_password_hash("admin123"),"admin"))
        con.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                    ("cashier",generate_password_hash("cashier123"),"cashier"))
    con.commit(); con.close()
