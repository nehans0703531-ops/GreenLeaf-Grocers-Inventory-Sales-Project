import os, csv, io, sqlite3
from datetime import date, datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, init_db
from reports import dashboard_metrics, sales_report, top_products, category_sales, slow_movers

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["DATABASE"] = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "greenleaf.db"))

def db():
    return get_db(app.config["DATABASE"])

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Administrator access is required.", "danger")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapped

@app.before_request
def ensure_db():
    init_db(app.config["DATABASE"])

@app.route("/")
def home():
    return redirect(url_for("dashboard") if session.get("user_id") else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username, password = request.form.get("username", "").strip(), request.form.get("password", "")
        con = db()
        user = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        con.close()
        if user and check_password_hash(user["password_hash"], password):
            session.update(user_id=user["user_id"], username=user["username"], role=user["role"])
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    con = db()
    metrics = dashboard_metrics(con)
    low = con.execute("SELECT * FROM products WHERE stock_qty <= reorder_level ORDER BY stock_qty").fetchall()
    expiry = con.execute("SELECT * FROM products WHERE expiry_date IS NOT NULL AND expiry_date <= ? ORDER BY expiry_date",
                         ((date.today()+timedelta(days=15)).isoformat(),)).fetchall()
    con.close()
    return render_template("dashboard.html", metrics=metrics, low=low, expiry=expiry)

@app.route("/products")
@login_required
def products():
    q = request.args.get("q", "").strip()
    con = db()
    rows = con.execute("""SELECT * FROM products WHERE name LIKE ? OR category LIKE ?
                          ORDER BY name""", (f"%{q}%", f"%{q}%")).fetchall()
    con.close()
    return render_template("products.html", products=rows, q=q)

@app.route("/products/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_product():
    if request.method == "POST":
        try:
            name=request.form["name"].strip(); category=request.form["category"].strip()
            price=float(request.form["unit_price"]); qty=int(request.form["stock_qty"])
            reorder=int(request.form["reorder_level"]); expiry=request.form.get("expiry_date") or None
            if not name or not category or price < 0 or qty < 0 or reorder < 0: raise ValueError()
            con=db()
            con.execute("""INSERT INTO products(name,category,unit_price,stock_qty,reorder_level,expiry_date)
                           VALUES(?,?,?,?,?,?)""",(name,category,price,qty,reorder,expiry))
            con.commit(); con.close()
            flash("Product added.", "success"); return redirect(url_for("products"))
        except (ValueError, KeyError):
            flash("Enter valid product details. Values cannot be negative.", "danger")
    return render_template("product_form.html", product=None)

@app.route("/products/<int:pid>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_product(pid):
    con=db(); product=con.execute("SELECT * FROM products WHERE product_id=?", (pid,)).fetchone()
    if not product: con.close(); flash("Product not found.", "danger"); return redirect(url_for("products"))
    if request.method == "POST":
        try:
            values=(request.form["name"].strip(),request.form["category"].strip(),float(request.form["unit_price"]),
                    int(request.form["stock_qty"]),int(request.form["reorder_level"]),request.form.get("expiry_date") or None,pid)
            if not values[0] or not values[1] or min(values[2:5]) < 0: raise ValueError()
            con.execute("""UPDATE products SET name=?,category=?,unit_price=?,stock_qty=?,reorder_level=?,expiry_date=?
                           WHERE product_id=?""", values)
            con.commit(); con.close(); flash("Product updated.", "success"); return redirect(url_for("products"))
        except (ValueError, KeyError):
            flash("Please enter valid non-negative values.", "danger")
    con.close()
    return render_template("product_form.html", product=product)

@app.route("/products/<int:pid>/delete", methods=["POST"])
@login_required
@admin_required
def delete_product(pid):
    con=db()
    used=con.execute("SELECT 1 FROM sale_items WHERE product_id=? LIMIT 1",(pid,)).fetchone()
    if used: flash("This product has sales history and cannot be deleted.", "danger")
    else:
        con.execute("DELETE FROM products WHERE product_id=?",(pid,)); con.commit(); flash("Product deleted.", "success")
    con.close(); return redirect(url_for("products"))

@app.route("/billing", methods=["GET", "POST"])
@login_required
def billing():
    con=db()
    products=con.execute("SELECT * FROM products WHERE stock_qty > 0 ORDER BY name").fetchall()
    if request.method == "POST":
        try:
            ids=request.form.getlist("product_id[]"); quantities=request.form.getlist("quantity[]")
            discount=float(request.form.get("discount", "0"))
            if not ids or discount < 0 or discount > 100: raise ValueError()
            items=[]; subtotal=0
            for pid, qty_s in zip(ids, quantities):
                qty=int(qty_s)
                if qty <= 0: raise ValueError()
                p=con.execute("SELECT * FROM products WHERE product_id=?", (int(pid),)).fetchone()
                if not p or p["stock_qty"] < qty: raise ValueError(f"Insufficient stock for {p['name'] if p else 'selected item'}.")
                items.append((p,qty)); subtotal += p["unit_price"]*qty
            total=round(subtotal*(1-discount/100),2)
            cur=con.cursor()
            now=datetime.now()
            cur.execute("INSERT INTO sales(sale_date,sale_time,user_id,total_amount) VALUES(?,?,?,?)",
                        (now.date().isoformat(),now.strftime("%H:%M:%S"),session["user_id"],total))
            sale_id=cur.lastrowid
            for p,qty in items:
                cur.execute("INSERT INTO sale_items(sale_id,product_id,quantity,price) VALUES(?,?,?,?)",
                            (sale_id,p["product_id"],qty,p["unit_price"]))
                cur.execute("UPDATE products SET stock_qty=stock_qty-? WHERE product_id=?",(qty,p["product_id"]))
            con.commit()
            con.close()
            return redirect(url_for("bill", sale_id=sale_id))
        except (ValueError, TypeError, sqlite3.Error) as e:
            con.rollback(); flash(str(e) or "Invalid bill. Check quantities and stock.", "danger")
    con.close()
    return render_template("billing.html", products=products)

@app.route("/bill/<int:sale_id>")
@login_required
def bill(sale_id):
    con=db()
    sale=con.execute("""SELECT s.*,u.username FROM sales s JOIN users u ON u.user_id=s.user_id
                        WHERE sale_id=?""",(sale_id,)).fetchone()
    items=con.execute("""SELECT p.name,si.quantity,si.price,si.quantity*si.price AS line_total
                         FROM sale_items si JOIN products p ON p.product_id=si.product_id WHERE si.sale_id=?""",(sale_id,)).fetchall()
    con.close()
    if not sale: flash("Bill not found.", "danger"); return redirect(url_for("billing"))
    return render_template("bill.html", sale=sale, items=items)

@app.route("/reports")
@login_required
@admin_required
def reports():
    start=request.args.get("start") or (date.today()-timedelta(days=30)).isoformat()
    end=request.args.get("end") or date.today().isoformat()
    con=db()
    daily=sales_report(con,start,end)
    top=top_products(con,start,end)
    cats=category_sales(con,start,end)
    slow=slow_movers(con)
    con.close()
    return render_template("reports.html", start=start,end=end,daily=daily,top=top,cats=cats,slow=slow)

@app.route("/export/sales.csv")
@login_required
@admin_required
def export_sales():
    start=request.args.get("start") or "2000-01-01"; end=request.args.get("end") or date.today().isoformat()
    con=db()
    rows=con.execute("""SELECT s.sale_id,s.sale_date,s.sale_time,u.username,s.total_amount
                        FROM sales s JOIN users u ON u.user_id=s.user_id
                        WHERE s.sale_date BETWEEN ? AND ? ORDER BY s.sale_date,s.sale_id""",(start,end)).fetchall()
    con.close()
    output=io.StringIO(); writer=csv.writer(output)
    writer.writerow(["sale_id","sale_date","sale_time","cashier","total_amount"])
    writer.writerows([tuple(r) for r in rows])
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition":"attachment; filename=sales_report.csv"})

@app.route("/import/products", methods=["GET","POST"])
@login_required
@admin_required
def import_products():
    if request.method=="POST":
        file=request.files.get("file")
        if not file or not file.filename.lower().endswith(".csv"):
            flash("Choose a CSV file.", "danger"); return redirect(url_for("import_products"))
        try:
            reader=csv.DictReader(io.StringIO(file.stream.read().decode("utf-8-sig")))
            con=db(); count=0
            for r in reader:
                price=float(r["unit_price"]); qty=int(r["stock_qty"]); reorder=int(r["reorder_level"])
                if price<0 or qty<0 or reorder<0: raise ValueError()
                con.execute("""INSERT INTO products(name,category,unit_price,stock_qty,reorder_level,expiry_date)
                               VALUES(?,?,?,?,?,?)""",(r["name"].strip(),r["category"].strip(),price,qty,reorder,r.get("expiry_date") or None))
                count+=1
            con.commit(); con.close(); flash(f"Imported {count} products.", "success")
        except Exception:
            flash("Import failed. Check CSV headers and non-negative numeric values.", "danger")
        return redirect(url_for("products"))
    return render_template("import.html")

if __name__ == "__main__":
    init_db(app.config["DATABASE"])
    app.run(debug=True)
