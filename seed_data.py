"""Generate 60 products and 650 sales across the previous six months."""
import random, sqlite3
from datetime import date, timedelta, datetime
from werkzeug.security import generate_password_hash
from database import init_db

DB="greenleaf.db"
random.seed(42)
init_db(DB)
con=sqlite3.connect(DB); con.execute("PRAGMA foreign_keys=ON")
categories={"Fruits":["Apple","Banana","Orange","Mango","Grapes","Papaya"],
"Vegetables":["Tomato","Potato","Onion","Carrot","Spinach","Cucumber"],
"Dairy":["Milk","Curd","Butter","Cheese","Paneer","Yogurt"],
"Bakery":["Bread","Bun","Cake","Cookies","Muffin","Rusk"],
"Staples":["Rice","Wheat Flour","Sugar","Salt","Lentils","Cooking Oil"],
"Snacks":["Chips","Biscuits","Nuts","Popcorn","Chocolate","Crackers"]}
ids=[]
for cat,names in categories.items():
    for name in names:
        cur=con.execute("INSERT INTO products(name,category,unit_price,stock_qty,reorder_level,expiry_date) VALUES(?,?,?,?,?,?)",
          (name,cat,round(random.uniform(12,250),2),random.randint(8,100),random.randint(8,20),
           (date.today()+timedelta(days=random.randint(2,180))).isoformat()))
        ids.append(cur.lastrowid)
for i in range(650):
    d=date.today()-timedelta(days=random.randint(0,179))
    user=random.choice([1,2])
    cur=con.execute("INSERT INTO sales(sale_date,sale_time,user_id,total_amount) VALUES(?,?,?,?)",(d.isoformat(),f"{random.randrange(8,22):02d}:{random.randrange(60):02d}:00",user,0))
    sid=cur.lastrowid; total=0
    for pid in random.sample(ids,random.randint(1,4)):
        qty=random.randint(1,3)
        p=con.execute("SELECT unit_price FROM products WHERE product_id=?",(pid,)).fetchone()
        price=p[0]; total+=qty*price
        con.execute("INSERT INTO sale_items(sale_id,product_id,quantity,price) VALUES(?,?,?,?)",(sid,pid,qty,price))
    con.execute("UPDATE sales SET total_amount=? WHERE sale_id=?",(round(total,2),sid))
con.commit(); con.close()
print("Seeded 60 products and 650 sales. Login: admin/admin123 or cashier/cashier123")
