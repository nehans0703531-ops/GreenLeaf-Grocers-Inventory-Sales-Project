def dashboard_metrics(con):
    row=con.execute("SELECT COALESCE(SUM(total_amount),0) revenue,COUNT(*) bills FROM sales WHERE sale_date=date('now','localtime')").fetchone()
    products=con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    low=con.execute("SELECT COUNT(*) FROM products WHERE stock_qty<=reorder_level").fetchone()[0]
    return {"today_revenue":row["revenue"],"today_bills":row["bills"],"products":products,"low_stock":low,
            "average_bill": row["revenue"]/row["bills"] if row["bills"] else 0}

def sales_report(con,start,end):
    return con.execute("""SELECT sale_date,COUNT(*) bills,SUM(total_amount) revenue FROM sales
                          WHERE sale_date BETWEEN ? AND ? GROUP BY sale_date ORDER BY sale_date""",(start,end)).fetchall()

def top_products(con,start,end):
    return con.execute("""SELECT p.name,SUM(si.quantity) quantity,SUM(si.quantity*si.price) revenue
                          FROM sale_items si JOIN sales s ON s.sale_id=si.sale_id
                          JOIN products p ON p.product_id=si.product_id
                          WHERE s.sale_date BETWEEN ? AND ? GROUP BY p.product_id
                          ORDER BY quantity DESC LIMIT 10""",(start,end)).fetchall()

def category_sales(con,start,end):
    return con.execute("""SELECT p.category,SUM(si.quantity*si.price) revenue
                          FROM sale_items si JOIN sales s ON s.sale_id=si.sale_id
                          JOIN products p ON p.product_id=si.product_id
                          WHERE s.sale_date BETWEEN ? AND ? GROUP BY p.category ORDER BY revenue DESC""",(start,end)).fetchall()

def slow_movers(con):
    return con.execute("""SELECT p.*,COALESCE(SUM(CASE WHEN s.sale_date>=date('now','-30 day') THEN si.quantity ELSE 0 END),0) sold_30
                          FROM products p LEFT JOIN sale_items si ON si.product_id=p.product_id
                          LEFT JOIN sales s ON s.sale_id=si.sale_id
                          GROUP BY p.product_id HAVING sold_30<=2 ORDER BY sold_30,p.name""").fetchall()
