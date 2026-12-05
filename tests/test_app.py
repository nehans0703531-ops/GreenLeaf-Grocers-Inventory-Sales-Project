import sqlite3
from werkzeug.security import generate_password_hash
from database import get_db
from app import app

def login(client,user="admin",pw="admin123"):
    return client.post("/login",data={"username":user,"password":pw},follow_redirects=True)

def add_product(path,name="Test Apple",qty=10):
    con=get_db(path); con.execute("INSERT INTO products(name,category,unit_price,stock_qty,reorder_level) VALUES(?,?,?,?,?)",(name,"Fruit",10,qty,2)); con.commit(); con.close()

def test_login_success(client): assert b"Dashboard" in login(client).data
def test_login_failure(client): assert b"Invalid username" in client.post("/login",data={"username":"x","password":"x"}).data
def test_dashboard_requires_login(client): assert b"Sign in" in client.get("/dashboard").data
def test_product_page_admin(client): login(client); assert b"Products" in client.get("/products").data
def test_add_product(client,tmp_path):
    login(client); p=str(tmp_path/"test.db"); add_product(p)
    assert b"Test Apple" in client.get("/products").data
def test_cashier_cannot_add_product(client):
    login(client,"cashier","cashier123")
    assert client.get("/products/add",follow_redirects=True).status_code==200
    assert b"Administrator access" in client.get("/products/add",follow_redirects=True).data
def test_billing_deducts_stock(client,tmp_path):
    login(client); path=str(tmp_path/"test.db"); add_product(path)
    con=get_db(path); pid=con.execute("SELECT product_id FROM products").fetchone()[0]; con.close()
    r=client.post("/billing",data={"product_id[]":[str(pid)],"quantity[]":["3"],"discount":"0"},follow_redirects=True)
    assert b"Sales receipt" in r.data
    con=get_db(path); assert con.execute("SELECT stock_qty FROM products WHERE product_id=?",(pid,)).fetchone()[0]==7; con.close()
def test_billing_rejects_overstock(client,tmp_path):
    login(client); path=str(tmp_path/"test.db"); add_product(path,qty=2)
    con=get_db(path); pid=con.execute("SELECT product_id FROM products").fetchone()[0]; con.close()
    r=client.post("/billing",data={"product_id[]":[str(pid)],"quantity[]":["5"],"discount":"0"},follow_redirects=True)
    assert b"Insufficient stock" in r.data
def test_billing_rejects_zero_quantity(client,tmp_path):
    login(client); path=str(tmp_path/"test.db"); add_product(path)
    con=get_db(path); pid=con.execute("SELECT product_id FROM products").fetchone()[0]; con.close()
    r=client.post("/billing",data={"product_id[]":[str(pid)],"quantity[]":["0"],"discount":"0"},follow_redirects=True)
    assert b"Invalid bill" in r.data
def test_reports_admin_only(client):
    login(client,"cashier","cashier123"); assert b"Administrator access" in client.get("/reports",follow_redirects=True).data
def test_logout(client):
    login(client); client.get("/logout"); assert b"Sign in" in client.get("/dashboard",follow_redirects=True).data
def test_csv_export_admin(client):
    login(client); assert client.get("/export/sales.csv").mimetype=="text/csv"
